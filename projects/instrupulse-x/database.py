"""SQLite persistence. All SQL parameters are supplied separately from query text."""
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
import random
from instrumentation import SENSORS, evaluate, summarize, validate_limits

class PlantDB:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.initialize()

    @contextmanager
    def connection(self):
        conn = sqlite3.connect(self.path, timeout=10)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        try:
            with conn:
                yield conn
        finally:
            conn.close()

    def initialize(self):
        with self.connection() as conn:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS settings (
                    sensor TEXT PRIMARY KEY, high_limit REAL NOT NULL
                );
                CREATE TABLE IF NOT EXISTS snapshots (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    recorded_at TEXT NOT NULL, source TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS readings (
                    snapshot_id INTEGER NOT NULL REFERENCES snapshots(id) ON DELETE CASCADE,
                    sensor TEXT NOT NULL,
                    raw REAL, value REAL, quality TEXT NOT NULL, status TEXT NOT NULL,
                    limit_at_save REAL NOT NULL,
                    PRIMARY KEY(snapshot_id, sensor)
                );
                CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
            """)
            for key, spec in SENSORS.items():
                conn.execute("INSERT OR IGNORE INTO settings VALUES (?,?)", (key, spec["default_limit"]))
            # Seed the demonstration once, not every time the program starts.
            if not conn.execute("SELECT 1 FROM meta WHERE key='seeded'").fetchone():
                now = datetime.now(timezone.utc)
                for index, (t, p, f, l) in enumerate([
                    (28, 9.6, 54, 68), (29, 10.1, 56, 70), (32, 11.2, 59, 72),
                    (36, 11.5, 60, 74), (38, 12.0, 61, 76), (42.5, 12.32, 62, 78)
                ]):
                    self._insert(conn, dict(temperature=t, pressure=p, flow=f, level=l),
                                 "Demo", (now - timedelta(minutes=(6-index)*5)).isoformat())
                conn.execute("INSERT INTO meta VALUES ('seeded','yes')")

    def _limits(self, conn):
        return {r["sensor"]: r["high_limit"] for r in conn.execute("SELECT * FROM settings")}

    def _insert(self, conn, values, source, timestamp=None):
        if not isinstance(values, dict) or set(values) != set(SENSORS):
            raise ValueError("Supply one input for each of the four instruments.")
        limits = self._limits(conn)
        stamp = timestamp or datetime.now(timezone.utc).isoformat()
        snapshot = conn.execute("INSERT INTO snapshots(recorded_at,source) VALUES (?,?)",
                                (stamp, source)).lastrowid
        for sensor in SENSORS:
            r = evaluate(sensor, values[sensor], limits[sensor])
            conn.execute("INSERT INTO readings VALUES (?,?,?,?,?,?,?)",
                         (snapshot, sensor, r["raw"], r["value"], r["quality"], r["status"], limits[sensor]))
        return snapshot

    def save(self, values):
        with self.connection() as conn:
            return self._insert(conn, values, "Manual")

    def configure(self, limits):
        clean = validate_limits(limits)
        with self.connection() as conn:
            conn.executemany("UPDATE settings SET high_limit=? WHERE sensor=?",
                             [(v, k) for k,v in clean.items()])
        return clean

    def generate(self, scenario, count):
        if scenario not in ("normal", "heating", "pressure", "fault"):
            raise ValueError("Unknown simulation scenario.")
        if type(count) is not int or not 1 <= count <= 30:
            raise ValueError("Choose an integer number of snapshots from 1 to 30.")
        rng = random.Random()
        with self.connection() as conn:
            for i in range(count):
                fraction = i / max(1,count-1)
                inputs = {"temperature": round(30 + rng.uniform(-2,4),1),
                          "pressure": round(12 + rng.uniform(-1,1),2),
                          "flow": round(62 + rng.uniform(-5,5),1), "level": round(74 + rng.uniform(-4,4),1)}
                if scenario == "heating": inputs["temperature"] = round(33 + 21*fraction,1)
                if scenario == "pressure": inputs["pressure"] = round(13 + 6.6*fraction,2)
                if scenario == "fault" and i % 3 == 0: inputs["pressure"] = 22.0
                self._insert(conn, inputs, "Scenario: "+scenario)
        return count

    def state(self, limit=200):
        """Read a consistent snapshot window; reports and graphs use the same rows."""
        with self.connection() as conn:
            # Explicit transaction keeps settings, history and totals consistent.
            conn.execute("BEGIN")
            limits = self._limits(conn)
            total = conn.execute("SELECT COUNT(*) FROM snapshots").fetchone()[0]
            rows = [dict(r) for r in conn.execute("""
                SELECT s.id AS snapshot_id, s.recorded_at, s.source,
                       r.sensor, r.raw, r.value, r.quality, r.status, r.limit_at_save
                FROM (SELECT * FROM snapshots ORDER BY id DESC LIMIT ?) AS s
                JOIN readings AS r ON r.snapshot_id=s.id
                ORDER BY s.id ASC, r.sensor ASC
            """, (limit,))]
        summary = {key: summarize([r for r in rows if r["sensor"]==key]) for key in SENSORS}
        latest_id = rows[-1]["snapshot_id"] if rows else None
        latest = {r["sensor"]:r for r in rows if r["snapshot_id"]==latest_id}
        return {"sensors": SENSORS, "limits": limits, "rows": rows,
                "summary": summary, "latest": latest, "total_snapshots": total,
                "window_snapshots": len(rows)//len(SENSORS), "selected_limit":limit}
