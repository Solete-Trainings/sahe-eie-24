from math import isfinite

def scale_pressure(current_ma):
    """Return classroom pressure in bar gauge, or raise for invalid input."""
    if not isfinite(current_ma) or not 4 <= current_ma <= 20:
        raise ValueError("Current must be finite and within 4–20 mA")
    return (current_ma - 4) * 10 / 16

if __name__ == "__main__":
    for current in (4.0, 12.0, 20.0):
        print(f"{current} mA → {scale_pressure(current):.2f} bar(g)")
