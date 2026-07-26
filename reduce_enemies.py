import json
import random

with open("levels/level3.json", "r") as f:
    data = json.load(f)

new_map = []
for row in data['map']:
    new_row = ""
    for char in row:
        if char in ('E', 'F', 'A'):
            # 60% chance to remove the enemy
            if random.random() < 0.6:
                new_row += ' '
            else:
                new_row += char
        else:
            new_row += char
    new_map.append(new_row)

data['map'] = new_map
with open("levels/level3.json", "w") as f:
    json.dump(data, f, indent=4)

print("Removed 60% of enemies from Level 3!")
