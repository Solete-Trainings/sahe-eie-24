# Lists hold multiple records; dictionaries name fields.
records = [
    {"tag": "TT-101", "value": 32.0, "unit": "°C"},
    {"tag": "PT-201", "value": 5.0, "unit": "bar(g)"},
    {"tag": "FT-301", "value": 62.0, "unit": "L/min"},
]
for record in records:
    print(record["tag"], record["value"], record["unit"])
