from importlib import import_module

scale_pressure = import_module("06_functions").scale_pressure

for raw in ("12", "22", "", "sensor error", "nan"):
    try:
        value = scale_pressure(float(raw))
    except (ValueError, TypeError):
        print(repr(raw), "→ INVALID")
    else:
        print(raw, "→", value, "bar(g)")
