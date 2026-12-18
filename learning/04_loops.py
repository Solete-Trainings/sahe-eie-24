# Loop through received samples and count high values.
readings = [29, 32, 35, 41, 42.5, 30]
high_count = 0
for value in readings:
    if value >= 40:
        high_count += 1
    print(value)
print("High readings:", high_count)
