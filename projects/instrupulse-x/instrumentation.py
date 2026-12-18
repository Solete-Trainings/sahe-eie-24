"""Engineering calculations for the fictional InstruPulse X classroom plant.

No real hardware, plant safety limits, or control logic are represented here.
"""
import math
from statistics import mean, pstdev

# Inputs are directly in engineering units except the pressure transmitter.
SENSORS = {
    "temperature": {"tag": "TT-101", "name": "Temperature", "raw_unit": "°C", "unit": "°C",
                    "raw_min": -20, "raw_max": 120, "minimum": -20, "maximum": 120,
                    "default_limit": 40, "default_raw": 32, "description": "Simulated temperature"},
    "pressure": {"tag": "PT-201", "name": "Pressure", "raw_unit": "mA", "unit": "bar(g)",
                 "raw_min": 4, "raw_max": 20, "minimum": 0, "maximum": 10,
                 "default_limit": 8, "default_raw": 12, "description": "4–20 mA → 0–10 bar gauge"},
    "flow": {"tag": "FT-301", "name": "Flow rate", "raw_unit": "L/min", "unit": "L/min",
             "raw_min": 0, "raw_max": 200, "minimum": 0, "maximum": 200,
             "default_limit": 90, "default_raw": 62, "description": "Simulated liquid flow"},
    "level": {"tag": "LT-401", "name": "Tank level", "raw_unit": "%", "unit": "%",
              "raw_min": 0, "raw_max": 100, "minimum": 0, "maximum": 100,
              "default_limit": 90, "default_raw": 78, "description": "Simulated tank fill percentage"},
}

def number(value):
    """Convert a value to a finite float, rejecting booleans and missing data."""
    if value is None or isinstance(value, bool):
        raise ValueError("A numeric value is required.")
    result = float(value)
    if not math.isfinite(result):
        raise ValueError("Value must be finite.")
    return result

def scale_pressure(current_ma):
    """Nominal scaling (not calibration): 4 mA = 0 and 20 mA = 10 bar(g)."""
    return (current_ma - 4.0) * 10.0 / 16.0

def evaluate(sensor, raw, threshold):
    """Return measured value, quality and current status for one input."""
    spec = SENSORS[sensor]
    if raw is None or (isinstance(raw, str) and not raw.strip()):
        return {"raw": None, "value": None, "quality": "MISSING", "status": "INVALID"}
    try:
        raw = number(raw)
    except (ValueError, TypeError, OverflowError):
        return {"raw": None, "value": None, "quality": "NON_NUMERIC", "status": "INVALID"}
    if not spec["raw_min"] <= raw <= spec["raw_max"]:
        return {"raw": raw, "value": None, "quality": "OUT_OF_RANGE", "status": "INVALID"}
    value = scale_pressure(raw) if sensor == "pressure" else raw
    return {"raw": raw, "value": value, "quality": "GOOD",
            "status": "HIGH" if value >= threshold else "NORMAL"}

def validate_limits(limits):
    if not isinstance(limits, dict) or set(limits) != set(SENSORS):
        raise ValueError("Provide a high limit for every instrument.")
    result = {}
    for key, spec in SENSORS.items():
        try:
            value = number(limits[key])
        except (ValueError, TypeError, OverflowError):
            raise ValueError(f"{spec['name']}: enter a finite numeric high limit.")
        if not spec["minimum"] <= value <= spec["maximum"]:
            raise ValueError(f"{spec['name']} limit must be within {spec['minimum']}–{spec['maximum']} {spec['unit']}.")
        result[key] = value
    return result

def summarize(rows):
    """Population SD describes all valid values in the selected dataset."""
    valid = [r["value"] for r in rows if r["quality"] == "GOOD"]
    return {"count": len(rows), "valid": len(valid), "invalid": len(rows) - len(valid),
            "high": sum(r["status"] == "HIGH" for r in rows),
            "normal": sum(r["status"] == "NORMAL" for r in rows),
            "min": min(valid) if valid else None, "max": max(valid) if valid else None,
            "mean": mean(valid) if valid else None, "std": pstdev(valid) if valid else None}
