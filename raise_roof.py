import json

levels = ['levels/level1.json', 'levels/level2.json', 'levels/level3.json', 'levels/level4.json']

for filename in levels:
    with open(filename, 'r') as f:
        data = json.load(f)
        
    map_data = data['map']
    
    # We want to add empty rows right below the top roof (which is at index 0).
    # What does an empty row look like?
    # We can just look at row 3 or construct one based on the length of the map row.
    width = len(map_data[0])
    
    # Let's find an empty row from the map itself to be safe,
    # or just construct one.
    # Level 1-4 walls are '1' on left and right, except level 3 which ends with spaces.
    # So we can just take map_data[1] and strip out any enemies (F, E, etc) and replace with spaces.
    
    empty_row = ""
    for char in map_data[1]:
        if char == '1':
            empty_row += '1'
        else:
            empty_row += ' '
            
    # Or even simpler, just '1' + ' ' * (width - 2) + map_data[0][-1]
    # Let's just create an empty row that matches the left and right borders of row 1.
    left_char = map_data[1][0]
    right_char = map_data[1][-1]
    constructed_empty_row = left_char + ' ' * (width - 2) + right_char
    
    # Let's add 10 rows
    for _ in range(10):
        map_data.insert(1, constructed_empty_row)
        
    data['map'] = map_data
    with open(filename, 'w') as f:
        json.dump(data, f, indent=4)
    print(f"Raised roof for {filename} by 10 blocks.")
