import json
import random

WIDTH_TILES = 300
HEIGHT_TILES = 15

for level_num in range(1, 6):
    map_rows = [[" " for _ in range(WIDTH_TILES)] for _ in range(HEIGHT_TILES)]

    # Set floor and ceiling
    for x in range(WIDTH_TILES):
        if random.random() > 0.15:
            map_rows[HEIGHT_TILES-1][x] = "1"
            map_rows[HEIGHT_TILES-2][x] = "1"
        else:
            map_rows[HEIGHT_TILES-1][x] = "2" # spike pit

    # Player start
    map_rows[HEIGHT_TILES-4][2] = "P"

    # Obstacles and enemies
    for x in range(10, WIDTH_TILES - 20):
        # Platforms
        if random.random() < 0.2:
            map_rows[HEIGHT_TILES-5][x] = "1"
            if x + 1 < WIDTH_TILES - 20 and random.random() < 0.5:
                map_rows[HEIGHT_TILES-5][x+1] = "1"
        
        # Question blocks
        if random.random() < 0.1:
            map_rows[HEIGHT_TILES-6][x] = "5"
            
        # Enemies
        if map_rows[HEIGHT_TILES-2][x] == "1":
            if random.random() < 0.1:
                map_rows[HEIGHT_TILES-3][x] = "E"
            elif random.random() < 0.05:
                map_rows[HEIGHT_TILES-3][x] = "A"
                
        if random.random() < 0.05:
            map_rows[HEIGHT_TILES-8][x] = "F"

    # Boss Arena
    for x in range(WIDTH_TILES - 15, WIDTH_TILES):
        map_rows[HEIGHT_TILES-1][x] = "1"
        map_rows[HEIGHT_TILES-2][x] = "1"

    map_rows[HEIGHT_TILES-3][WIDTH_TILES - 8] = "Z" # Boss
    map_rows[HEIGHT_TILES-4][WIDTH_TILES - 2] = "G" # Goal

    # Convert to strings
    map_strings = ["".join(row) for row in map_rows]

    data = {"map": map_strings}

    with open(f"levels/mystery{level_num}.json", "w") as f:
        json.dump(data, f, indent=4)
