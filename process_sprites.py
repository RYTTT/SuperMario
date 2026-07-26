import os
from PIL import Image, ImageChops

def trim_and_transparent(image_path, out_path, size):
    img = Image.open(image_path).convert("RGBA")
    
    # White background threshold
    # Make anything close to white transparent
    data = img.getdata()
    new_data = []
    for item in data:
        # Check if pixel is close to white
        if item[0] > 240 and item[1] > 240 and item[2] > 240:
            new_data.append((255, 255, 255, 0))
        else:
            new_data.append(item)
    img.putdata(new_data)
    
    # Trim transparent borders
    bg = Image.new(img.mode, img.size, (255, 255, 255, 0))
    diff = ImageChops.difference(img, bg)
    diff = ImageChops.add(diff, diff, 2.0, -100)
    bbox = diff.getbbox()
    if bbox:
        img = img.crop(bbox)
        
    # Resize to target size
    img = img.resize(size, Image.Resampling.NEAREST)
    
    # Save
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    img.save(out_path)
    print(f"Saved {out_path}")

sprites = [
    ("/Users/ruotingyang/.gemini/antigravity-ide/brain/61b68780-5013-4b64-b252-805b92054ca7/player_sprite_1783193745272.png", 
     "/Users/ruotingyang/Documents/Taotao/SuperMario/assets/sprites/player.png", (36, 40)),
     
    ("/Users/ruotingyang/.gemini/antigravity-ide/brain/61b68780-5013-4b64-b252-805b92054ca7/enemy_sprite_1783193759679.png", 
     "/Users/ruotingyang/Documents/Taotao/SuperMario/assets/sprites/enemy.png", (36, 32)),
     
    ("/Users/ruotingyang/.gemini/antigravity-ide/brain/61b68780-5013-4b64-b252-805b92054ca7/crystal_sprite_1783193766477.png", 
     "/Users/ruotingyang/Documents/Taotao/SuperMario/assets/sprites/crystal.png", (20, 20)),
     
    ("/Users/ruotingyang/.gemini/antigravity-ide/brain/61b68780-5013-4b64-b252-805b92054ca7/portal_sprite_1783193773956.png", 
     "/Users/ruotingyang/Documents/Taotao/SuperMario/assets/sprites/portal.png", (40, 80))
]

for in_path, out_path, size in sprites:
    trim_and_transparent(in_path, out_path, size)
