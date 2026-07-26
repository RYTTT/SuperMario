import pygame
import os
from .settings import *

class Assets:
    _cache = {}
    current_character = "Astronaut"

    @staticmethod
    def _load_image(name, fallback_func):
        if name in Assets._cache:
            return Assets._cache[name]
        
        path = os.path.join("assets", "sprites", f"{name}.png")
        if os.path.exists(path):
            try:
                img = pygame.image.load(path).convert_alpha()
                Assets._cache[name] = img
                return img
            except pygame.error:
                pass
        
        img = fallback_func()
        Assets._cache[name] = img
        return img

    @staticmethod
    def get_surface(width, height, color):
        surf = pygame.Surface((width, height))
        surf.fill(color)
        return surf

    @staticmethod
    def get_player_image(is_flipped=False, state="Small", is_jumping=False, player_id=1):
        def fallback():
            surf = pygame.Surface((TILE_SIZE - 4, TILE_SIZE), pygame.SRCALPHA)
            
            # Suit Color based on state and player_id
            if player_id == 2:
                suit_color = (255, 0, 0) # Fully Red
                trim_color = (200, 0, 0)
                belt_color = (150, 0, 0)
                boot_color = (100, 0, 0)
            else:
                suit_color = (0, 0, 255) # Fully Blue
                trim_color = (0, 0, 200)
                belt_color = (0, 0, 150)
                boot_color = (0, 0, 100)
            
            if Assets.current_character == "Alien":
                suit_color = (50, 200, 50) # Green alien skin
                trim_color = (30, 150, 30)
                belt_color = (20, 100, 20)
            elif Assets.current_character == "Robot":
                suit_color = (180, 180, 190) # Metallic silver
                trim_color = (100, 100, 120)
                belt_color = (50, 50, 60)
            
            if state == "Fire":
                suit_color = (255, 100, 100)
                trim_color = (200, 50, 50)
                belt_color = (150, 0, 0)
                boot_color = (100, 0, 0)
            elif state == "Ice":
                suit_color = (150, 200, 255)
                trim_color = (100, 150, 200)
                belt_color = (50, 100, 150)
                boot_color = (30, 80, 120)
            
            # We will draw the character facing right.
            # Backpack
            pygame.draw.rect(surf, trim_color, (0, 8, 10, 22), border_radius=2)
            pygame.draw.rect(surf, belt_color, (0, 26, 4, 4)) # Thruster nozzle
            
            # Left Arm (behind body)
            pygame.draw.rect(surf, suit_color, (18, 16, 6, 12), border_radius=2)
            
            # Jetpack Flames (if jumping)
            if is_jumping:
                pygame.draw.polygon(surf, (255, 100, 0), [(0, 30), (4, 30), (2, 38)]) # Orange flame
                pygame.draw.polygon(surf, (255, 250, 0), [(1, 30), (3, 30), (2, 35)]) # Yellow core
            
            # Left Leg (behind)
            pygame.draw.rect(surf, suit_color, (12, 26, 6, 10))
            pygame.draw.rect(surf, boot_color, (12, 36, 8, 4), border_radius=2)
            
            # Body
            pygame.draw.rect(surf, suit_color, (8, 14, 14, 14), border_radius=4)
            # Belt
            pygame.draw.rect(surf, belt_color, (8, 24, 14, 3))
            
            # Right Leg (front)
            pygame.draw.rect(surf, suit_color, (20, 26, 6, 10))
            pygame.draw.rect(surf, boot_color, (20, 36, 8, 4), border_radius=2)
            
            # Right Arm (front)
            pygame.draw.rect(surf, suit_color, (14, 16, 6, 12), border_radius=2)
            # Glove
            pygame.draw.rect(surf, trim_color, (14, 26, 6, 4), border_radius=1)
            
            # Helmet (Head)
            pygame.draw.rect(surf, suit_color, (8, 0, 18, 16), border_radius=6)
            
            if Assets.current_character == "Alien":
                # Alien eyes
                pygame.draw.circle(surf, (0, 0, 0), (18, 8), 2)
                pygame.draw.circle(surf, (0, 0, 0), (22, 8), 2)
            elif Assets.current_character == "Robot":
                # Robot glowing eye
                pygame.draw.rect(surf, (255, 0, 0), (16, 6, 8, 4))
            else:
                # Visor
                visor_color = (50, 180, 255) if state != "Ice" else (50, 50, 255)
                pygame.draw.rect(surf, visor_color, (16, 4, 10, 8), border_radius=3)
                # Visor Reflection (Shiny)
                pygame.draw.rect(surf, (200, 240, 255), (22, 6, 2, 2))
                
            return surf
            
        base_img = Assets._load_image(f"player_{state}_{player_id}", fallback)
        if is_flipped:
            return pygame.transform.flip(base_img, False, True)
        return base_img
    
    @staticmethod
    def get_tile_image(type_id, theme="castle"):
        surf = pygame.Surface((TILE_SIZE, TILE_SIZE))
        if type_id == 1:  # Floor/wall
            if theme == "grass":
                import random
                # Dirt with noise
                surf.fill((101, 67, 33)) 
                for _ in range(50):
                    px = random.randint(0, TILE_SIZE-1)
                    py = random.randint(12, TILE_SIZE-1)
                    c = random.randint(60, 110)
                    pygame.draw.rect(surf, (c, c-30, c-40), (px, py, 2, 2))
                # Grass top with blades
                pygame.draw.rect(surf, (34, 139, 34), (0, 0, TILE_SIZE, 12))
                for _ in range(60):
                    px = random.randint(0, TILE_SIZE-1)
                    py = random.randint(0, 11)
                    shade = random.randint(100, 200)
                    pygame.draw.line(surf, (0, shade, 0), (px, py), (px, py + random.randint(3, 6)), 2)
            elif theme == "planet":
                import random
                surf.fill((70, 60, 90)) # Dark purplish grey moon rock
                pygame.draw.rect(surf, (40, 30, 60), surf.get_rect(), 2)
                # Draw craters
                for _ in range(3):
                    px = random.randint(5, TILE_SIZE-10)
                    py = random.randint(5, TILE_SIZE-10)
                    r = random.randint(3, 8)
                    pygame.draw.ellipse(surf, (50, 40, 70), (px, py, r*2, int(r*1.5)))
                    pygame.draw.arc(surf, (30, 20, 40), (px, py, r*2, int(r*1.5)), 0, 3.14, 2)
            elif theme == "jungle":
                import random
                surf.fill((34, 100, 34)) # Deep jungle green
                pygame.draw.rect(surf, (20, 70, 20), surf.get_rect(), 2)
                # Draw moss/vines
                for _ in range(5):
                    pygame.draw.circle(surf, (40, 120, 40), (random.randint(5, TILE_SIZE-5), random.randint(5, TILE_SIZE-5)), random.randint(4, 10))
            else:
                surf.fill((120, 120, 120))
                pygame.draw.rect(surf, (80, 80, 80), surf.get_rect(), 2)
                pygame.draw.line(surf, (80, 80, 80), (0, 20), (40, 20), 2)
                pygame.draw.line(surf, (80, 80, 80), (20, 0), (20, 20), 2)
                pygame.draw.line(surf, (80, 80, 80), (10, 20), (10, 40), 2)
                pygame.draw.line(surf, (80, 80, 80), (30, 20), (30, 40), 2)
        elif type_id == 2:  # Fire (floor)
            surf = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
            # Outer Red/Orange
            pygame.draw.polygon(surf, (255, 50, 0), [(0, TILE_SIZE), (8, 15), (15, 25), (TILE_SIZE//2, 5), (25, 25), (32, 15), (TILE_SIZE, TILE_SIZE)])
            # Mid Orange
            pygame.draw.polygon(surf, (255, 150, 0), [(4, TILE_SIZE), (10, 22), (16, 30), (TILE_SIZE//2, 14), (24, 30), (30, 22), (TILE_SIZE-4, TILE_SIZE)])
            # Inner Yellow
            pygame.draw.polygon(surf, (255, 255, 0), [(12, TILE_SIZE), (TILE_SIZE//2, 24), (TILE_SIZE-12, TILE_SIZE)])
        elif type_id == 3:  # Fire (ceiling)
            surf = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
            # Outer Red/Orange
            pygame.draw.polygon(surf, (255, 50, 0), [(0, 0), (8, TILE_SIZE-15), (15, TILE_SIZE-25), (TILE_SIZE//2, TILE_SIZE-5), (25, TILE_SIZE-25), (32, TILE_SIZE-15), (TILE_SIZE, 0)])
            # Mid Orange
            pygame.draw.polygon(surf, (255, 150, 0), [(4, 0), (10, TILE_SIZE-22), (16, TILE_SIZE-30), (TILE_SIZE//2, TILE_SIZE-14), (24, TILE_SIZE-30), (30, TILE_SIZE-22), (TILE_SIZE-4, 0)])
            # Inner Yellow
            pygame.draw.polygon(surf, (255, 255, 0), [(12, 0), (TILE_SIZE//2, TILE_SIZE-24), (TILE_SIZE-12, 0)])
        elif type_id == 4:  # Breakable
            if theme == "grass":
                surf.fill((205, 133, 63)) # Light brick color
                pygame.draw.rect(surf, (139, 69, 19), surf.get_rect(), 2)
                pygame.draw.line(surf, (139, 69, 19), (0, 20), (40, 20), 2)
                pygame.draw.line(surf, (139, 69, 19), (20, 0), (20, 20), 2)
            elif theme == "planet":
                surf.fill((30, 200, 150)) # Glowing cyan alien crystal
                pygame.draw.rect(surf, (10, 150, 100), surf.get_rect(), 2)
                pygame.draw.polygon(surf, (100, 255, 200), [(5, 20), (20, 5), (35, 20), (20, 35)], 2)
            elif theme == "jungle":
                surf.fill((101, 67, 33)) # Dark wood
                pygame.draw.rect(surf, (80, 50, 20), surf.get_rect(), 2)
                # Vines across
                pygame.draw.line(surf, (0, 150, 0), (0, 0), (TILE_SIZE, TILE_SIZE), 3)
                pygame.draw.line(surf, (0, 130, 0), (0, TILE_SIZE//2), (TILE_SIZE//2, TILE_SIZE), 2)
            else:
                surf.fill((139, 69, 19)) # Brown
                pygame.draw.rect(surf, (160, 82, 45), surf.get_rect(), 2)
        elif type_id == 5:  # Item block
            surf.fill((255, 215, 0)) # Gold
            pygame.draw.rect(surf, (218, 165, 32), surf.get_rect(), 2)
            font = pygame.font.SysFont(None, 36)
            q_surf = font.render("?", True, (255, 255, 255))
            q_rect = q_surf.get_rect(center=(TILE_SIZE//2, TILE_SIZE//2))
            surf.blit(q_surf, q_rect)
        elif type_id == 6:  # Star block
            surf.fill((255, 140, 0)) # Dark Orange
            pygame.draw.rect(surf, (200, 100, 0), surf.get_rect(), 2)
            font = pygame.font.SysFont(None, 36)
            q_surf = font.render("*", True, (255, 255, 255))
            q_rect = q_surf.get_rect(center=(TILE_SIZE//2, TILE_SIZE//2 + 5))
            surf.blit(q_surf, q_rect)
        elif type_id == 7:  # Pipe
            surf.fill((0, 200, 0)) # Green
            pygame.draw.rect(surf, (0, 100, 0), surf.get_rect(), 3)
            # Add pipe highlight
            pygame.draw.line(surf, (100, 255, 100), (4, 4), (4, TILE_SIZE - 4), 4)
        return surf

    @staticmethod
    def get_crystal_image():
        def fallback():
            surf = pygame.Surface((TILE_SIZE//2, TILE_SIZE//2), pygame.SRCALPHA)
            pygame.draw.polygon(surf, COIN_COLOR, [(TILE_SIZE//4, 0), (TILE_SIZE//2, TILE_SIZE//4), (TILE_SIZE//4, TILE_SIZE//2), (0, TILE_SIZE//4)])
            return surf
        return Assets._load_image("crystal", fallback)

    @staticmethod
    def get_enemy_image(theme="planet"):
        def fallback():
            surf = pygame.Surface((TILE_SIZE - 4, TILE_SIZE - 4), pygame.SRCALPHA)
            if theme == "grass":
                # Angry Mushroom
                pygame.draw.ellipse(surf, (200, 50, 50), (4, 4, 28, 16)) # Cap
                pygame.draw.ellipse(surf, (255, 255, 255), (8, 8, 8, 8)) # Spot
                pygame.draw.ellipse(surf, (255, 255, 255), (20, 6, 6, 6)) # Spot
                pygame.draw.rect(surf, (240, 220, 200), (12, 16, 12, 16), border_radius=4) # Stem
                # Angry eyes
                pygame.draw.line(surf, (0, 0, 0), (14, 20), (18, 22), 2)
                pygame.draw.line(surf, (0, 0, 0), (22, 20), (18, 22), 2)
            elif theme == "castle":
                # Stone Gargoyle head
                pygame.draw.ellipse(surf, (120, 120, 120), (6, 6, 24, 24))
                pygame.draw.polygon(surf, (100, 100, 100), [(6, 10), (0, 0), (12, 6)])
                pygame.draw.polygon(surf, (100, 100, 100), [(30, 10), (36, 0), (24, 6)])
                pygame.draw.circle(surf, (255, 0, 0), (12, 16), 3) # Eye
                pygame.draw.circle(surf, (255, 0, 0), (24, 16), 3) # Eye
            elif theme == "jungle":
                # Toxic Frog
                pygame.draw.ellipse(surf, (50, 200, 50), (4, 16, 28, 16)) # Body
                pygame.draw.circle(surf, (200, 200, 0), (10, 12), 6) # Eye bulge
                pygame.draw.circle(surf, (200, 200, 0), (26, 12), 6) # Eye bulge
                pygame.draw.circle(surf, (0, 0, 0), (10, 12), 2)
                pygame.draw.circle(surf, (0, 0, 0), (26, 12), 2)
            else:
                # Alien head (back layer)
                pygame.draw.circle(surf, (50, 255, 50), (18, 14), 7)
                # Alien eyes
                pygame.draw.ellipse(surf, (0, 0, 0), (13, 11, 4, 6))
                pygame.draw.ellipse(surf, (0, 0, 0), (19, 11, 4, 6))
                
                # Glass Dome (transparent overlay)
                dome = pygame.Surface((TILE_SIZE - 4, TILE_SIZE - 4), pygame.SRCALPHA)
                pygame.draw.ellipse(dome, (150, 220, 255, 100), (6, 2, 24, 20))
                surf.blit(dome, (0, 0))
                pygame.draw.arc(surf, (200, 255, 255), (6, 2, 24, 20), 0, 3.1415, 2)
                
                # UFO Base (Metallic)
                pygame.draw.ellipse(surf, (80, 80, 100), (2, 16, 32, 12))
                pygame.draw.ellipse(surf, (130, 130, 150), (4, 18, 28, 8))
                
                # Glowing lights
                pygame.draw.circle(surf, (255, 50, 50), (10, 22), 2)
                pygame.draw.circle(surf, (255, 255, 50), (18, 23), 2)
                pygame.draw.circle(surf, (50, 255, 255), (26, 22), 2)
                
                # Thruster flame
                flame = pygame.Surface((TILE_SIZE - 4, TILE_SIZE - 4), pygame.SRCALPHA)
                pygame.draw.polygon(flame, (0, 255, 255, 150), [(12, 26), (24, 26), (20, 34), (16, 34)])
                surf.blit(flame, (0, 0))
                
            return surf
        key = f"enemy_{theme}"
        return Assets._load_image(key, fallback)

    @staticmethod
    def get_flying_enemy_image(theme="planet"):
        def fallback():
            surf = pygame.Surface((TILE_SIZE, TILE_SIZE - 4), pygame.SRCALPHA)
            if theme == "grass":
                # Hornet/Wasp
                pygame.draw.ellipse(surf, (255, 200, 0), (12, 10, 16, 12)) # Body
                pygame.draw.line(surf, (0, 0, 0), (16, 10), (16, 22), 2) # Stripe
                pygame.draw.line(surf, (0, 0, 0), (22, 10), (22, 22), 2) # Stripe
                pygame.draw.polygon(surf, (200, 200, 255, 150), [(16, 10), (8, 0), (12, 10)]) # Left wing
                pygame.draw.polygon(surf, (200, 200, 255, 150), [(24, 10), (32, 0), (28, 10)]) # Right wing
                pygame.draw.circle(surf, (0, 0, 0), (14, 16), 2)
            elif theme == "castle":
                # Stone Bat
                pygame.draw.ellipse(surf, (100, 100, 100), (14, 10, 12, 14)) # Body
                pygame.draw.polygon(surf, (80, 80, 80), [(14, 14), (0, 4), (10, 20)]) # L wing
                pygame.draw.polygon(surf, (80, 80, 80), [(26, 14), (40, 4), (30, 20)]) # R wing
                pygame.draw.circle(surf, (255, 0, 0), (18, 14), 2)
                pygame.draw.circle(surf, (255, 0, 0), (22, 14), 2)
            elif theme == "jungle":
                # Jungle Bug
                pygame.draw.ellipse(surf, (150, 0, 255), (10, 12, 20, 10))
                pygame.draw.circle(surf, (255, 0, 0), (14, 16), 3)
                pygame.draw.circle(surf, (255, 0, 0), (26, 16), 3)
                pygame.draw.polygon(surf, (0, 255, 100, 150), [(14, 12), (6, 2), (18, 12)])
                pygame.draw.polygon(surf, (0, 255, 100, 150), [(26, 12), (34, 2), (22, 12)])
            else:
                # Mechanical Drone Wings
                pygame.draw.polygon(surf, (100, 100, 120), [(14, 16), (2, 4), (6, 24)]) # Left wing
                pygame.draw.polygon(surf, (100, 100, 120), [(TILE_SIZE-14, 16), (TILE_SIZE-2, 4), (TILE_SIZE-6, 24)]) # Right wing
                # Neon accents on wings
                pygame.draw.line(surf, (0, 255, 255), (12, 16), (4, 8), 2)
                pygame.draw.line(surf, (0, 255, 255), (TILE_SIZE-12, 16), (TILE_SIZE-4, 8), 2)
                # Drone Body
                pygame.draw.ellipse(surf, (60, 60, 80), (12, 8, 16, 20))
                pygame.draw.ellipse(surf, (40, 40, 60), (14, 10, 12, 16))
                # Glowing Red Eye (Cylon scanner style)
                pygame.draw.rect(surf, (255, 0, 0), (16, 14, 8, 4), border_radius=2)
                pygame.draw.circle(surf, (255, 100, 100), (20, 16), 2)
            return surf
        key = f"flying_enemy_{theme}"
        return Assets._load_image(key, fallback)

    @staticmethod
    def get_armored_enemy_image(is_shell=False, theme="planet"):
        def fallback():
            if is_shell:
                surf = pygame.Surface((TILE_SIZE - 4, TILE_SIZE - 12), pygame.SRCALPHA)
                if theme == "grass":
                    pygame.draw.ellipse(surf, (139, 69, 19), surf.get_rect()) # Wood log
                    pygame.draw.ellipse(surf, (100, 50, 10), surf.get_rect(), 3)
                elif theme == "castle":
                    pygame.draw.rect(surf, (100, 100, 100), surf.get_rect(), border_radius=4) # Stone block
                    pygame.draw.line(surf, (60, 60, 60), (4, 4), (32, 24), 2)
                elif theme == "jungle":
                    pygame.draw.ellipse(surf, (0, 100, 0), surf.get_rect()) # Spiky seed
                    pygame.draw.circle(surf, (0, 150, 0), (18, 14), 10)
                else:
                    pygame.draw.rect(surf, (150, 150, 150), surf.get_rect(), border_radius=8) # Silver shell
                    pygame.draw.rect(surf, (100, 100, 100), surf.get_rect(), 3, border_radius=8)
                    pygame.draw.line(surf, (0, 255, 255), (6, 8), (26, 8), 2) # Glowing defense slit
            else:
                surf = pygame.Surface((TILE_SIZE - 4, TILE_SIZE - 4), pygame.SRCALPHA)
                if theme == "grass":
                    # Wood Golem
                    pygame.draw.rect(surf, (139, 69, 19), (8, 8, 20, 28), border_radius=4)
                    pygame.draw.rect(surf, (100, 50, 10), (12, 12, 12, 12))
                    pygame.draw.circle(surf, (0, 255, 0), (14, 16), 2)
                    pygame.draw.circle(surf, (0, 255, 0), (22, 16), 2)
                    pygame.draw.line(surf, (0, 200, 0), (4, 14), (8, 20), 4) # arm
                    pygame.draw.line(surf, (0, 200, 0), (32, 14), (28, 20), 4) # arm
                elif theme == "castle":
                    # Haunted Armor
                    pygame.draw.rect(surf, (120, 120, 120), (10, 4, 16, 28), border_radius=2)
                    pygame.draw.rect(surf, (80, 80, 80), (12, 8, 12, 8)) # face opening
                    pygame.draw.circle(surf, (255, 0, 0), (16, 12), 2)
                    pygame.draw.circle(surf, (255, 0, 0), (20, 12), 2)
                    pygame.draw.rect(surf, (100, 100, 100), (4, 12, 6, 16))
                    pygame.draw.rect(surf, (100, 100, 100), (26, 12, 6, 16))
                elif theme == "jungle":
                    # Spiky Turtle
                    pygame.draw.ellipse(surf, (0, 100, 0), (4, 12, 28, 20))
                    pygame.draw.ellipse(surf, (200, 150, 50), (12, 16, 12, 12))
                    pygame.draw.circle(surf, (255, 0, 0), (10, 20), 2)
                    pygame.draw.polygon(surf, (0, 150, 0), [(12, 12), (18, 4), (24, 12)]) # spike
                else:
                    # Bipedal Combat Robot
                    pygame.draw.rect(surf, (120, 120, 130), (8, 8, 16, 16), border_radius=3)
                    pygame.draw.rect(surf, (90, 90, 100), (10, 0, 12, 10), border_radius=2)
                    pygame.draw.rect(surf, (0, 255, 255), (12, 2, 8, 4))
                    pygame.draw.rect(surf, (100, 100, 110), (4, 10, 4, 10))
                    pygame.draw.rect(surf, (100, 100, 110), (24, 10, 4, 10))
                    pygame.draw.rect(surf, (70, 70, 80), (6, 24, 8, 8), border_radius=2)
                    pygame.draw.rect(surf, (70, 70, 80), (18, 24, 8, 8), border_radius=2)
                    pygame.draw.circle(surf, (40, 40, 40), (10, 28), 2)
                    pygame.draw.circle(surf, (40, 40, 40), (22, 28), 2)
            return surf
        key = f"armored_shell_{theme}" if is_shell else f"armored_{theme}"
        return Assets._load_image(key, fallback)

    @staticmethod
    def get_boss_image(is_shell=False, theme="planet"):
        def fallback():
            size = int(TILE_SIZE * 3.5)
            if is_shell:
                surf = pygame.Surface((size - 4, size - 12), pygame.SRCALPHA)
                if theme == "grass":
                    pygame.draw.ellipse(surf, (100, 150, 50), surf.get_rect())
                    pygame.draw.ellipse(surf, (50, 100, 0), surf.get_rect(), 5)
                elif theme == "castle":
                    pygame.draw.ellipse(surf, (80, 80, 80), surf.get_rect())
                    pygame.draw.ellipse(surf, (150, 0, 0), surf.get_rect(), 5)
                elif theme == "jungle":
                    pygame.draw.ellipse(surf, (100, 50, 100), surf.get_rect())
                    pygame.draw.ellipse(surf, (200, 200, 0), surf.get_rect(), 5)
                else:
                    pygame.draw.ellipse(surf, (20, 0, 100), surf.get_rect())
                    pygame.draw.ellipse(surf, (150, 0, 0), surf.get_rect(), 5)
            else:
                surf = pygame.Surface((size - 4, size - 8), pygame.SRCALPHA)
                if theme == "grass":
                    surf.fill((100, 150, 50))
                    pygame.draw.circle(surf, (255, 255, 0), (int(size*0.25), int(size*0.25)), int(size*0.1))
                    pygame.draw.circle(surf, (255, 255, 0), (size - int(size*0.25), int(size*0.25)), int(size*0.1))
                    pygame.draw.rect(surf, (50, 100, 0), surf.get_rect(), 5)
                elif theme == "castle":
                    surf.fill((80, 80, 80))
                    pygame.draw.circle(surf, (255, 0, 0), (int(size*0.25), int(size*0.25)), int(size*0.1))
                    pygame.draw.circle(surf, (255, 0, 0), (size - int(size*0.25), int(size*0.25)), int(size*0.1))
                    pygame.draw.rect(surf, (150, 0, 0), surf.get_rect(), 5)
                elif theme == "jungle":
                    surf.fill((100, 50, 100))
                    pygame.draw.circle(surf, (200, 200, 0), (int(size*0.25), int(size*0.25)), int(size*0.1))
                    pygame.draw.circle(surf, (200, 200, 0), (size - int(size*0.25), int(size*0.25)), int(size*0.1))
                    pygame.draw.rect(surf, (200, 200, 0), surf.get_rect(), 5)
                else:
                    surf.fill((20, 0, 100)) # Dark blue body
                    pygame.draw.circle(surf, (255, 0, 0), (int(size*0.25), int(size*0.25)), int(size*0.1)) # Red eye
                    pygame.draw.circle(surf, (255, 0, 0), (size - int(size*0.25), int(size*0.25)), int(size*0.1)) # Red eye
                    pygame.draw.rect(surf, (150, 0, 0), surf.get_rect(), 5) # Spiky red trim
            return surf
        key = f"boss_shell_{theme}" if is_shell else f"boss_{theme}"
        return Assets._load_image(key, fallback)

    @staticmethod
    def get_hard_boss_image(is_shell=False, theme="planet"):
        def fallback():
            size = int(TILE_SIZE * 3.5)
            if is_shell:
                surf = pygame.Surface((size - 4, size - 12), pygame.SRCALPHA)
                pygame.draw.ellipse(surf, (40, 40, 40), surf.get_rect()) # Charcoal body
                pygame.draw.ellipse(surf, (255, 50, 0), surf.get_rect(), 8) # Magma trim
            else:
                surf = pygame.Surface((size - 4, size - 8), pygame.SRCALPHA)
                surf.fill((40, 40, 40)) # Charcoal body
                
                # V-shaped angry eyes
                pygame.draw.line(surf, (255, 0, 0), (int(size*0.1), int(size*0.1)), (int(size*0.4), int(size*0.3)), 8)
                pygame.draw.line(surf, (255, 0, 0), (size - 4 - int(size*0.1), int(size*0.1)), (size - 4 - int(size*0.4), int(size*0.3)), 8)
                
                # Magma Core
                pygame.draw.circle(surf, (255, 150, 0), (int(size/2), int(size/2)), int(size*0.2))
                
                pygame.draw.rect(surf, (255, 50, 0), surf.get_rect(), 8) # Magma trim
            return surf
        key = f"hard_boss_shell_{theme}" if is_shell else f"hard_boss_{theme}"
        return Assets._load_image(key, fallback)

    @staticmethod
    def get_portal_image():
        def fallback():
            surf = pygame.Surface((TILE_SIZE, TILE_SIZE * 2))
            surf.fill(PORTAL_COLOR)
            return surf
        return Assets._load_image("portal", fallback)

    @staticmethod
    def get_mushroom_image():
        def fallback():
            surf = pygame.Surface((TILE_SIZE - 4, TILE_SIZE - 4), pygame.SRCALPHA)
            pygame.draw.ellipse(surf, (255, 50, 50), (0, 0, TILE_SIZE - 4, TILE_SIZE - 16))
            pygame.draw.ellipse(surf, (255, 255, 255), (6, 4, 8, 8))
            pygame.draw.ellipse(surf, (255, 255, 255), (22, 4, 8, 8))
            pygame.draw.rect(surf, (255, 200, 150), (10, TILE_SIZE - 20, 16, 16))
            return surf
        return Assets._load_image("mushroom", fallback)

    @staticmethod
    def get_fire_flower_image():
        def fallback():
            surf = pygame.Surface((TILE_SIZE - 4, TILE_SIZE - 4), pygame.SRCALPHA)
            pygame.draw.ellipse(surf, (255, 100, 0), (4, 4, TILE_SIZE - 12, TILE_SIZE - 12))
            pygame.draw.ellipse(surf, (255, 255, 0), (10, 10, TILE_SIZE - 24, TILE_SIZE - 24))
            pygame.draw.rect(surf, (0, 200, 0), (16, TILE_SIZE - 12, 4, 8)) # Stem
            return surf
        return Assets._load_image("fire_flower", fallback)

    @staticmethod
    def get_ice_flower_image():
        def fallback():
            surf = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
            pygame.draw.circle(surf, (150, 255, 255), (TILE_SIZE//2, TILE_SIZE//2), 12)
            pygame.draw.circle(surf, (255, 255, 255), (TILE_SIZE//2, TILE_SIZE//2), 6)
            pygame.draw.rect(surf, (0, 200, 100), (TILE_SIZE//2 - 2, TILE_SIZE//2 + 12, 4, 10))
            return surf
        return Assets._load_image("ice_flower", fallback)

    @staticmethod
    def get_star_image():
        def fallback():
            surf = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
            import math
            points = []
            for i in range(10):
                angle = i * math.pi / 5 - math.pi / 2
                r = 15 if i % 2 == 0 else 6
                points.append((TILE_SIZE//2 + math.cos(angle)*r, TILE_SIZE//2 + math.sin(angle)*r))
            pygame.draw.polygon(surf, (255, 255, 0), points)
            pygame.draw.polygon(surf, (255, 150, 0), points, 2)
            return surf
        return Assets._load_image("star", fallback)

    @staticmethod
    def get_fireball_image():
        def fallback():
            surf = pygame.Surface((12, 12), pygame.SRCALPHA)
            pygame.draw.circle(surf, (255, 100, 0), (6, 6), 6)
            pygame.draw.circle(surf, (255, 200, 0), (6, 6), 4)
            pygame.draw.circle(surf, (255, 255, 255), (6, 6), 2)
            return surf
        return Assets._load_image("fireball", fallback)

    @staticmethod
    def get_iceball_image():
        def fallback():
            surf = pygame.Surface((12, 12), pygame.SRCALPHA)
            pygame.draw.circle(surf, (100, 200, 255), (6, 6), 6)
            pygame.draw.circle(surf, (200, 240, 255), (6, 6), 4)
            pygame.draw.circle(surf, (255, 255, 255), (6, 6), 2)
            return surf
        return Assets._load_image("iceball", fallback)

    @staticmethod
    def get_bush_image():
        def fallback():
            surf = pygame.Surface((TILE_SIZE * 2, TILE_SIZE), pygame.SRCALPHA)
            # Draw a fluffy bush using intersecting circles
            pygame.draw.circle(surf, (34, 139, 34), (20, 25), 15)
            pygame.draw.circle(surf, (34, 139, 34), (40, 15), 20)
            pygame.draw.circle(surf, (34, 139, 34), (60, 25), 15)
            # Highlights
            pygame.draw.circle(surf, (50, 205, 50), (40, 15), 15)
            pygame.draw.circle(surf, (50, 205, 50), (20, 25), 10)
            pygame.draw.circle(surf, (50, 205, 50), (60, 25), 10)
            return surf
        return Assets._load_image("bush", fallback)
