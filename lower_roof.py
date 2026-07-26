import json

levels = ['levels/level1.json', 'levels/level2.json', 'levels/level3.json', 'levels/level4.json']

for filename in levels:
    with open(filename, 'r') as f:
        data = json.load(f)
        
    map_data = data['map']
    
    # We added 10 empty rows at index 1. To revert, we delete indices 1 to 10.
    # We will just delete index 1 ten times.
    for _ in range(10):
        if len(map_data) > 2: # Safety check to ensure we don't delete everything
            map_data.pop(1)
            
    data['map'] = map_data
    with open(filename, 'w') as f:
        json.dump(data, f, indent=4)
    print(f"Lowered roof for {filename} by 10 blocks (reverted to original).")
