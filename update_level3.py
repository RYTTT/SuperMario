import json

def remove_lava_from_ceiling():
    with open("levels/level3.json", "r") as f:
        data = json.load(f)
        
    map_data = data["map"]
    # Replace '3' with ' ' in the map
    new_map = []
    for line in map_data:
        new_map.append(line.replace('3', ' '))
        
    with open("levels/level3.json", "w") as f:
        json.dump({"map": new_map}, f, indent=4)

if __name__ == "__main__":
    remove_lava_from_ceiling()
    print("Updated level3.json")
