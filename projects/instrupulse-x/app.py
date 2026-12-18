"""Start the local InstruPulse X server: python app.py
Python 3.10+; no third-party libraries are needed.
"""
import argparse
import csv
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import io
import json
from pathlib import Path
from urllib.parse import parse_qs, urlparse
from database import PlantDB
from instrumentation import SENSORS

ROOT = Path(__file__).resolve().parent
STATIC = ROOT / "static"

def make_handler(db):
    class Handler(BaseHTTPRequestHandler):
        def respond(self, status, content, content_type, filename=None):
            if isinstance(content, str):
                content = content.encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(content)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            if filename:
                self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
            self.end_headers()
            self.wfile.write(content)

        def json_response(self, status, data):
            self.respond(status, json.dumps(data, ensure_ascii=False, allow_nan=False),
                         "application/json; charset=utf-8")

        def window(self, query):
            number = int(query.get("limit", ["200"])[0])
            if not 1 <= number <= 5000:
                raise ValueError("History window must be 1–5000 snapshots.")
            return number

        def do_GET(self):
            request = urlparse(self.path)
            query = parse_qs(request.query)
            try:
                if request.path == "/api/state":
                    self.json_response(200, db.state(self.window(query)))
                elif request.path == "/api/report.csv":
                    state = db.state(self.window(query))
                    selected = query.get("sensor", ["all"])[0]
                    if selected != "all" and selected not in SENSORS:
                        raise ValueError("Unknown instrument.")
                    stream = io.StringIO(newline="")
                    writer = csv.writer(stream)
                    writer.writerow(["snapshot_id","timestamp_utc","source","tag","instrument","raw_input","raw_unit",
                                     "engineering_value","engineering_unit","quality","status","high_limit_at_save"])
                    for r in state["rows"]:
                        if selected == "all" or r["sensor"] == selected:
                            spec = SENSORS[r["sensor"]]
                            writer.writerow([r["snapshot_id"], r["recorded_at"], r["source"], spec["tag"],spec["name"],
                                             r["raw"], spec["raw_unit"], r["value"], spec["unit"], r["quality"],
                                             r["status"],r["limit_at_save"]])
                    self.respond(200, "\ufeff"+stream.getvalue(), "text/csv; charset=utf-8", "instrupulse_report.csv")
                else:
                    assets = {"/": ("index.html","text/html; charset=utf-8"),
                              "/style.css": ("style.css","text/css; charset=utf-8"),
                              "/app.js": ("app.js","text/javascript; charset=utf-8"),
                              "/assets/plant.jpg": ("assets/plant.jpg","image/jpeg"),
                              "/assets/motor.jpg": ("assets/motor.jpg","image/jpeg"),
                              "/favicon.svg": ("favicon.svg","image/svg+xml")}
                    if request.path not in assets:
                        self.json_response(404, {"error": "Page not found."})
                        return
                    filename, mime = assets[request.path]
                    self.respond(200, (STATIC/filename).read_bytes(), mime)
            except ValueError as error:
                self.json_response(400, {"error": str(error)})
            except OSError:
                self.json_response(500, {"error": "Could not read the local project file."})

        def do_POST(self):
            try:
                if self.headers.get("Content-Type", "").split(";")[0] != "application/json":
                    raise ValueError("Expected application/json.")
                origin = self.headers.get("Origin")
                if origin and origin not in (f"http://{self.headers.get('Host')}",):
                    self.json_response(403, {"error": "This local API accepts same-origin requests only."})
                    return
                length = int(self.headers.get("Content-Length", "0"))
                if not 1 <= length <= 16384:
                    raise ValueError("Invalid request size.")
                payload = json.loads(self.rfile.read(length))
                if not isinstance(payload, dict):
                    raise ValueError("Expected a JSON object.")
                route = urlparse(self.path).path
                if route == "/api/snapshot":
                    id = db.save(payload.get("values"))
                    self.json_response(201, {"message": f"Snapshot #{id} saved.", "id": id})
                elif route == "/api/config":
                    limits = db.configure(payload.get("limits"))
                    self.json_response(200, {"message": "Thresholds updated for future snapshots.", "limits": limits})
                elif route == "/api/generate":
                    count = db.generate(payload.get("scenario"), payload.get("count"))
                    self.json_response(201, {"message": f"{count} simulated snapshots saved."})
                else:
                    self.json_response(404, {"error": "API endpoint not found."})
            except (ValueError, TypeError, OverflowError) as error:
                self.json_response(400, {"error": str(error)})
            except Exception as error:
                print("Local server error:", type(error).__name__, error)
                self.json_response(500, {"error": "Could not complete the request. Check the terminal."})
    return Handler

def main():
    parser = argparse.ArgumentParser(description="InstruPulse X — offline teaching web application")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--db", default=str(ROOT / "data" / "instrupulse.sqlite3"))
    args = parser.parse_args()
    db = PlantDB(args.db)
    try:
        server = ThreadingHTTPServer(("127.0.0.1", args.port), make_handler(db))
    except OSError as error:
        print(f"Unable to start on port {args.port}: {error}. Try python app.py --port 8001")
        return
    print("\nINSTRUPULSE X — CLASSROOM SIMULATION")
    print(f"Open http://localhost:{server.server_port} in your browser.")
    print("Database:", db.path)
    print("Press Ctrl+C to stop. No internet connection or pip install required.\n", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping InstruPulse X.")
    finally:
        server.server_close()

if __name__ == "__main__":
    main()
