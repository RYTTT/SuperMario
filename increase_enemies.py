import json
import glob
import random

def add_flying_enemies():
    level_files = glob.glob("levels/level*.json")
    for file in level_files:
        with open(file, 'r') as f:
            data = json.load(f)
            
        map_data = data["map"]
        new_map = []
        for i, row in enumerate(map_data):
            new_row = ""
            for j, cell in enumerate(row):
                if cell == ' ' and j > 10 and j < len(row) - 10:
                    # 0.5% chance to spawn a flying enemy in empty space
                    # Only spawn in the upper half of the screen
                    if random.random() < 0.005 and i < 8: 
                        new_row += 'F'
                    else:
                        new_row += cell
                else:
                    new_row += cell
            new_map.append(new_row)
            
        with open(file, 'w') as f:
            json.dump({"map": new_map}, f, indent=4)
            
if __name__ == "__main__":
    add_flying_enemies()
    print("Flying enemies sprinkled into levels!")
