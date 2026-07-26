import json
import glob

for filepath in glob.glob("levels/level*.json"):
    with open(filepath, 'r') as f:
        data = json.load(f)

    level_map = data['map']
    
    # Strip any extra underground lines
    if len(level_map) > 15:
        level_map = level_map[:15]
        
    # Remove any W or w pipes
    for i in range(len(level_map)):
        level_map[i] = level_map[i].replace('W', ' ').replace('w', ' ')
        
    data['map'] = level_map

    with open(filepath, 'w') as f:
        json.dump(data, f, indent=4)

print("Reverted pipes from all levels!")
