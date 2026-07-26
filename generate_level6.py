import json

l6 = [
    "1" * 150,
    "1" + " " * 148 + "1",
    "1" + " " * 148 + "1",
    "1" + " " * 148 + "1",
    "1" + " " * 148 + "1",
    "1" + " " * 148 + "1",
    "1" + " " * 148 + "1",
    "1" + " " * 148 + "1",
    "1" + " " * 148 + "1",
    "1  P" + " " * 71 + "Z" + " " * 72 + "1",
    "1" * 150,
    "1" * 150,
    "1" * 150,
    "1" * 150,
    "1" * 150
]

data = {"map": l6}

with open("levels/level6.json", 'w') as f:
    json.dump(data, f, indent=4)

print("Generated epic Boss arena for Level 6!")
