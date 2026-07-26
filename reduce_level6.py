import json

l6 = [
    "1" * 40,
    "1" + " " * 38 + "1",
    "1" + " " * 38 + "1",
    "1" + " " * 38 + "1",
    "1" + " " * 38 + "1",
    "1" + " " * 38 + "1",
    "1" + " " * 38 + "1",
    "1" + " " * 38 + "1",
    "1" + " " * 38 + "1",
    "1 P" + " " * 30 + "Z    1",
    "1" * 40,
    "1" * 40,
    "1" * 40,
    "1" * 40,
    "1" * 40
]

data = {"map": l6}
with open("levels/level6.json", 'w') as f:
    json.dump(data, f, indent=4)
print("Shrunk Level 6 to tight arena")
