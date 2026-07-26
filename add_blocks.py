import json
import glob
import random

for filepath in glob.glob("levels/*.json"):
    with open(filepath, 'r') as f:
        data = json.load(f)
    
    map_data = data['map']
    # Find average ground level to place blocks appropriately
    # The map is typically 15-18 rows tall. The player usually walks on row 13 or 14.
    # Good block heights are usually around rows 8-11.
    for i, row in enumerate(map_data):
        if 8 <= i <= 11:
            new_row = list(row)
            # Iterate through the columns, skipping the edges
            for j in range(5, len(new_row) - 5):
                if new_row[j] == ' ' and random.random() < 0.05:
                    # Make sure there isn't a block directly above or below to avoid weird clusters
                    if map_data[i-1][j] == ' ' and map_data[i+1][j] == ' ':
                        new_row[j] = '?'
            map_data[i] = "".join(new_row)
            
    data['map'] = map_data
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=4)

