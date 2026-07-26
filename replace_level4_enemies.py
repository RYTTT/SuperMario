import json

filepath = "levels/level4.json"
with open(filepath, 'r') as f:
    data = json.load(f)

new_map = []
for row in data['map']:
    new_map.append(row.replace('F', 'E'))

data['map'] = new_map
with open(filepath, 'w') as f:
    json.dump(data, f, indent=4)

print("Replaced all Flying Enemies (F) with standard Enemies (E) in Level 4!")
