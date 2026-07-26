import json

for i in range(1, 4):
    filename = f'levels/level{i}.json'
    with open(filename, 'r') as f:
        data = json.load(f)
        
    map_data = data['map']
    
    new_map = []
    for row_idx, row in enumerate(map_data):
        # Only replace spaces with '2' on the primary ground rows
        # In level1, the ground is row 12 and 13.
        # In level3, the ground is row 13 and 14.
        if (i == 1 and row_idx in [12, 13]) or (i == 3 and row_idx in [13, 14]):
            new_row = ""
            for char in row:
                if char == ' ':
                    new_row += '2'
                else:
                    new_row += char
            new_map.append(new_row)
        else:
            new_map.append(row)
            
    data['map'] = new_map
    with open(filename, 'w') as f:
        json.dump(data, f, indent=4)
    print(f"Updated {filename}")
