import json
import os

def insert_staircase_and_bush(filepath):
    if not os.path.exists(filepath): return
    with open(filepath, 'r') as f:
        data = json.load(f)
    
    map_data = data['map']
    new_map = [list(row) for row in map_data]
    height = len(new_map)
    width = len(new_map[0])
    
    # Add some bushes (M) on top of floor '1's
    for r in range(height-1):
        for c in range(10, width-10):
            if new_map[r+1][c] == '1' and new_map[r][c] == ' ':
                if c % 25 == 0:
                    new_map[r][c] = 'M'
    
    # Add a small staircase
    # Find a flat patch of floor
    for r in range(height-1):
        for c in range(30, width-30, 50):
            # Check if there is flat floor for 5 blocks and empty space above
            try:
                if all(new_map[r+1][c+i] == '1' for i in range(5)):
                    if all(new_map[r-j][c+i] == ' ' for i in range(5) for j in range(5)):
                        # build stair
                        for step in range(4):
                            for i in range(step, 4):
                                new_map[r-step][c+i] = '1'
            except IndexError:
                pass
    
    data['map'] = ["".join(row) for row in new_map]
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=4)

insert_staircase_and_bush("levels/level1.json")
insert_staircase_and_bush("levels/level2.json")
insert_staircase_and_bush("levels/level3.json")
print("Added stairs and bushes to levels 1-3!")
