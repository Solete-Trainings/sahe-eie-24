from math import isfinite

class TemperatureSensor:
    def __init__(self, tag, high_limit):
        self.tag = tag
        self.high_limit = high_limit

    def status(self, value):
        if not isfinite(value) or not 0 <= value <= 100:
            return "INVALID"
        return "HIGH" if value >= self.high_limit else "NORMAL"

sensor = TemperatureSensor("TT-101", 40.0)
for value in (32.0, 42.5, 150.0):
    print(sensor.tag, value, sensor.status(value))
