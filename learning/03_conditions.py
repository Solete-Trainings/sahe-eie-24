# A classroom example, not a protective alarm.
temperature_c = 42.5
limit = 40.0
if not 0 <= temperature_c <= 100:
    print("INVALID")
elif temperature_c >= limit:
    print("HIGH")
else:
    print("NORMAL")
