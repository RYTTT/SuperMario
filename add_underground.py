import json

with open("levels/level1.json", 'r') as f:
    data = json.load(f)

l1 = data['map']

has_pipe = False
for row in l1:
    if 'W' in row or 'w' in row:
        has_pipe = True
        break

if not has_pipe:
    # Add a pipe to the overworld at column 30, right on the floor (usually 2 lines from the bottom of the original section)
    # Let's find the floor:
    floor_idx = len(l1) - 2
    row_floor = list(l1[floor_idx])
    row_floor[30] = 'W'
    l1[floor_idx] = "".join(row_floor)
    
    # Create underground (15 lines tall)
    underground = [
        "1" * len(l1[0]),
        "1" + " " * (len(l1[0])-2) + "1",
        "1" + " " * (len(l1[0])-2) + "1",
        "1" + " " * (len(l1[0])-2) + "1",
        "1" + " " * (len(l1[0])-2) + "1",
        "1" + " " * (len(l1[0])-2) + "1",
        "1" + " " * (len(l1[0])-2) + "1",
        "1" + " " * (len(l1[0])-2) + "1",
        "1" + " " * (len(l1[0])-2) + "1",
        "1" + " " * (len(l1[0])-2) + "1",
        "1" + " " * (len(l1[0])-2) + "1",
        "1" + " " * (len(l1[0])-2) + "1",
        "1" + " " * (len(l1[0])-2) + "1",
        "1" * len(l1[0]),
        "1" * len(l1[0])
    ]
    
    # Add crystals (C) and the exit pipe (w) in the underground
    row_u_12 = list(underground[12])
    for i in range(40, 50):
        row_u_12[i] = 'C'
    row_u_12[30] = 'w'
    underground[12] = "".join(row_u_12)
    
    l1.extend(underground)
    data['map'] = l1
    
    with open("levels/level1.json", 'w') as f:
        json.dump(data, f, indent=4)
    print("Level 1 updated with underground area!")
else:
    print("Level 1 already has pipes.")
