# Examples of common data types and arithmetic.
sensor = "PT-201"         # str
current_ma = 12.0         # float
samples = 60              # int
valid = True              # bool
pressure = (current_ma - 4) * 10 / 16
for value in (sensor, current_ma, samples, valid, pressure):
    print(value, type(value).__name__)
