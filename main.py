import pygame
import sys
import os
import json

from game.settings import *
from game.level import Level
from game.camera import Camera
from game.ui import UI
from game.assets import Assets

class Game:
    def __init__(self):
        pygame.init()
        pygame.mixer.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Gravity Shift")
        
        # Load and play background music
        try:
            pygame.mixer.music.load("assets/bgm.ogg")
            pygame.mixer.music.set_volume(0.5)
            pygame.mixer.music.play(-1)
        except pygame.error:
            print("Warning: Could not load assets/bgm2.ogg")
        self.clock = pygame.time.Clock()
        self.ui = UI(self.screen)
        
        self.level_files = [
            "levels/level1.json",
            "levels/level2.json",
            "levels/level3.json",
            "levels/level4.json",
            "levels/level5.json",
            "levels/level6.json",
            "levels/mystery1.json",
            "levels/mystery2.json",
            "levels/mystery3.json",
            "levels/mystery4.json",
            "levels/mystery5.json",
            "levels/level12.json"
        ]
        self.current_level_idx = 3
        self.score = 0
        self.lives = 10
        self.boss_hp = 2
        
        self.state = "START" # START, SHOP, PLAYING, GAME_OVER, WIN
        self.menu_selection = -1 # -1 for Full Campaign, 0+ for specific levels
        self.num_players = 1
        
        self.save_file = "save_data.json"
        self.total_crystals = 0
        self.unlocked_characters = ["Astronaut"]
        self.unlocked_powerups = ["Small", "Big", "Fire", "Ice"]
        self.current_character = "Astronaut"
        self.powerups = self.unlocked_powerups
        self.powerup_selection = 0
        self.shop_selection = 0
        self.shop_items = [
            {"type": "header", "name": "--- CHARACTERS ---"},
            {"name": "Alien", "type": "character", "cost": 50},
            {"name": "Robot", "type": "character", "cost": 100},
            {"type": "header", "name": "--- POWERUPS ---"},
            {"name": "Star", "type": "powerup", "cost": 200},
            {"name": "AntiGrav", "type": "powerup", "cost": 300},
            {"type": "header", "name": "--- LEVELS ---"},
            {"name": "Mystery", "type": "level", "cost": 250, "filepath": "levels/mystery6.json"},
            {"name": "Mystery", "type": "level", "cost": 500, "filepath": "levels/mystery7.json"},
            {"name": "Mystery", "type": "level", "cost": 750, "filepath": "levels/mystery8.json"},
            {"name": "Mystery", "type": "level", "cost": 1000, "filepath": "levels/mystery9.json"},
            {"name": "Mystery", "type": "level", "cost": 1500, "filepath": "levels/mystery10.json"},
            {"type": "header", "name": "--- THEMES ---"},
            {"name": "planet", "type": "theme", "cost": 0},
            {"name": "grass", "type": "theme", "cost": 150},
            {"name": "castle", "type": "theme", "cost": 150},
            {"name": "jungle", "type": "theme", "cost": 150}
        ]
        self.level = None
        self.camera = None
        self.unlocked_levels = []
        self.load_save()
        
    def load_save(self):
        if os.path.exists(self.save_file):
            try:
                with open(self.save_file, "r") as f:
                    data = json.load(f)
                    self.total_crystals = data.get("total_crystals", 0)
                    self.unlocked_characters = data.get("unlocked_characters", ["Astronaut"])
                    self.unlocked_powerups = data.get("unlocked_powerups", ["Small", "Big", "Fire", "Ice"])
                    self.unlocked_levels = data.get("unlocked_levels", [])
                    self.current_character = data.get("current_character", "Astronaut")
                    self.unlocked_themes = data.get("unlocked_themes", ["planet"])
                    self.current_theme = data.get("current_theme", "planet")
            except:
                pass
                
        if not hasattr(self, "unlocked_themes"):
            self.unlocked_themes = ["planet"]
        if not hasattr(self, "current_theme"):
            self.current_theme = "planet"
            
        Assets.current_character = self.current_character
        self.powerups = self.unlocked_powerups
        for lvl in self.unlocked_levels:
            if lvl not in self.level_files:
                self.level_files.append(lvl)

    def save_game(self):
        data = {
            "total_crystals": self.total_crystals,
            "unlocked_characters": self.unlocked_characters,
            "unlocked_powerups": self.unlocked_powerups,
            "unlocked_levels": getattr(self, "unlocked_levels", []),
            "unlocked_themes": getattr(self, "unlocked_themes", ["planet"]),
            "current_character": self.current_character,
            "current_theme": getattr(self, "current_theme", "planet")
        }
        with open(self.save_file, "w") as f:
            json.dump(data, f)

    def load_level(self, carry_over_state=False):
        self.boss_hp = 2
        prev_state = self.powerups[self.powerup_selection]
        if carry_over_state and self.level and len(self.level.players) > 0:
            prev_state = self.level.players[0].state
            
        filepath = self.level_files[self.current_level_idx]
        if not os.path.exists(filepath):
            print(f"Error: Could not find {filepath}")
            sys.exit(1)
            
        theme = getattr(self, "current_theme", "planet")
        if self.current_level_idx >= 6:
            themes = ["grass", "planet", "castle", "jungle"]
            theme = themes[self.current_level_idx % len(themes)]
            
        self.level = Level(filepath, theme=theme, num_players=self.num_players)
        self.camera = Camera(self.level.width, self.level.height)
        for p in self.level.players:
            p.set_state(prev_state)
            
        if "level1.json" in filepath:
            self.story_text = "The ancient Gravity Crystal has been shattered and stolen by the Magma Core! You must traverse the cosmos to retrieve the shards and restore balance."
        elif "level6.json" in filepath:
            self.story_text = "You've reached the enemy's outer fortress! Defeat the Guardian to continue your pursuit of the Magma Core."
        elif "level12.json" in filepath:
            self.story_text = "This is it. The Magma Core's lair. Reclaim the final shard!"
        else:
            self.story_text = None

        if "level6" in filepath or "level12" in filepath:
            level_text = "BOSS LEVEL"
        elif "mystery" in filepath:
            level_text = "Mystery"
        else:
            level_text = f"Level: {self.current_level_idx + 1}"
        pygame.display.set_caption(f"Gravity Shift - {level_text}")

    def handle_damage(self, player):
        if player.invincible_timer == 0:
            if self.current_level_idx == 5 and self.boss_hp > 1:
                self.boss_hp -= 1
                player.invincible_timer = 60
            elif player.state == "Big":
                player.shrink()
            else:
                player.dead = True
                if all(p.dead for p in self.level.players):
                    self.lives -= 1
                    if self.lives > 0:
                        self.load_level()
                        self.state = "PLAYING"
                    else:
                        self.state = "GAME_OVER"

    def events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mouse_pos = event.pos
                if self.state == "START":
                    # Check powerup clicks
                    start_x = SCREEN_WIDTH/2 - 120
                    y = SCREEN_HEIGHT/2 + 100
                    for i in range(len(self.powerups)):
                        x = start_x + i * 80
                        rect = pygame.Rect(x - 40, y - 40, 80, 80)
                        if rect.collidepoint(mouse_pos):
                            self.powerup_selection = i
                elif self.state == "PLAYING":
                    if hasattr(self, 'ui') and getattr(self.ui, 'pause_button_rect', None) and self.ui.pause_button_rect.collidepoint(mouse_pos):
                        self.state = "PAUSED"
                elif self.state == "PAUSED":
                    if hasattr(self, 'ui') and getattr(self.ui, 'pause_button_rect', None) and self.ui.pause_button_rect.collidepoint(mouse_pos):
                        self.state = "PLAYING"
                elif self.state == "SHOP":
                    start_y = 150
                    half_len = len(self.shop_items) // 2 + len(self.shop_items) % 2
                    for i, item in enumerate(self.shop_items):
                        if item["type"] != "header":
                            col = 0 if i < half_len else 1
                            row_idx = i if i < half_len else i - half_len
                            x_center = SCREEN_WIDTH/4 if col == 0 else 3*SCREEN_WIDTH/4
                            y_pos = 150 + row_idx * 45
                            
                            rect = pygame.Rect(0, 0, SCREEN_WIDTH/2 - 40, 40)
                            rect.center = (x_center, y_pos)
                            if rect.collidepoint(mouse_pos):
                                self.shop_selection = i
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                
                if self.state == "START":
                    if event.key == pygame.K_1:
                        self.num_players = 1
                    elif event.key == pygame.K_2:
                        self.num_players = 2
                    elif event.key == pygame.K_s:
                        self.state = "SHOP"
                        self.shop_selection = 0
                    elif event.key == pygame.K_LEFT:
                        self.menu_selection = max(-1, self.menu_selection - 1)
                    elif event.key == pygame.K_RIGHT:
                        self.menu_selection = min(len(self.level_files) - 1, self.menu_selection + 1)
                    elif event.key == pygame.K_UP:
                        self.powerup_selection = max(0, self.powerup_selection - 1)
                    elif event.key == pygame.K_DOWN:
                        self.powerup_selection = min(len(self.powerups) - 1, self.powerup_selection + 1)
                    elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                        self.score = 0
                        self.lives = 10
                        if self.menu_selection == -1:
                            self.current_level_idx = 0
                        else:
                            self.current_level_idx = self.menu_selection
                        self.load_level()
                        if getattr(self, "story_text", None):
                            self.state = "STORY"
                        else:
                            self.state = "PLAYING"
                elif self.state == "SHOP":
                    if event.key == pygame.K_ESCAPE or event.key == pygame.K_s:
                        self.state = "START"
                    elif event.key == pygame.K_UP:
                        self.shop_selection -= 1
                        while self.shop_selection >= 0 and self.shop_items[self.shop_selection]["type"] == "header":
                            self.shop_selection -= 1
                        self.shop_selection = max(0, self.shop_selection)
                    elif event.key == pygame.K_DOWN:
                        self.shop_selection += 1
                        while self.shop_selection < len(self.shop_items) and self.shop_items[self.shop_selection]["type"] == "header":
                            self.shop_selection += 1
                        self.shop_selection = min(len(self.shop_items) - 1, self.shop_selection)
                    elif event.key == pygame.K_t:
                        item = self.shop_items[self.shop_selection]
                        if item["type"] == "character":
                            if item["name"] in self.unlocked_characters:
                                self.current_character = item["name"]
                                Assets.current_character = self.current_character
                                self.save_game()
                            elif self.total_crystals >= item["cost"]:
                                self.total_crystals -= item["cost"]
                                self.unlocked_characters.append(item["name"])
                                self.current_character = item["name"]
                                Assets.current_character = self.current_character
                                self.save_game()
                        elif item["type"] == "powerup":
                            if item["name"] not in self.unlocked_powerups and self.total_crystals >= item["cost"]:
                                self.total_crystals -= item["cost"]
                                self.unlocked_powerups.append(item["name"])
                                self.powerups = self.unlocked_powerups
                                self.save_game()
                        elif item["type"] == "level":
                            if item["filepath"] not in getattr(self, "unlocked_levels", []) and self.total_crystals >= item["cost"]:
                                self.total_crystals -= item["cost"]
                                if not hasattr(self, "unlocked_levels"):
                                    self.unlocked_levels = []
                                self.unlocked_levels.append(item["filepath"])
                                if item["filepath"] not in self.level_files:
                                    self.level_files.append(item["filepath"])
                                self.save_game()
                        elif item["type"] == "theme":
                            if item["name"] in getattr(self, "unlocked_themes", ["planet"]):
                                self.current_theme = item["name"]
                                self.save_game()
                            elif self.total_crystals >= item["cost"]:
                                self.total_crystals -= item["cost"]
                                if not hasattr(self, "unlocked_themes"):
                                    self.unlocked_themes = ["planet"]
                                self.unlocked_themes.append(item["name"])
                                self.current_theme = item["name"]
                                self.save_game()
                elif self.state == "PLAYING":
                    if event.key == pygame.K_p or event.key == pygame.K_ESCAPE:
                        self.state = "PAUSED"
                    elif event.key == pygame.K_r:
                        self.load_level() # Restart level
                    elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                        # Warp pipe check for active players pressing down
                        for player in self.level.players:
                            if player.dead: continue
                            
                            # Check if the correct down key was pressed for this player
                            is_down = (event.key == pygame.K_s and player.input_scheme == "WASD") or \
                                      (event.key == pygame.K_DOWN and player.input_scheme == "ARROWS")
                                      
                            if is_down:
                                for entrance in self.level.warp_entrances:
                                    if player.rect.colliderect(entrance.rect):
                                        if len(self.level.warp_exits) > 0:
                                            target = self.level.warp_exits[0]
                                            player.rect.bottom = target.rect.top
                                            player.vel_y = 0
                                            break
                                for exit_pipe in self.level.warp_exits:
                                    if player.rect.colliderect(exit_pipe.rect):
                                        if len(self.level.warp_entrances) > 0:
                                            target = self.level.warp_entrances[0]
                                            player.rect.bottom = target.rect.top
                                            player.vel_y = 0
                                            break
                elif self.state == "PAUSED":
                    if event.key == pygame.K_p or event.key == pygame.K_ESCAPE:
                        self.state = "PLAYING"
                    elif event.key == pygame.K_q:
                        self.state = "START"
                elif self.state == "STORY":
                    if event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                        self.state = "PLAYING"
                elif self.state == "GAME_OVER" or self.state == "WIN":
                    if event.key == pygame.K_r:
                        self.score = 0
                        self.lives = 10
                        self.current_level_idx = 0
                        self.state = "START"

    def update(self):
        if self.state == "PLAYING" and self.level and len(self.level.players) > 0:
            self.level.tiles.update()
            
            active_players = [p for p in self.level.players if not p.dead]
            if not active_players:
                return
                
            for player in active_players:
                player.update(self.level.tiles, self.level)
            
            for enemy in self.level.enemies:
                if type(enemy).__name__ == "Boss":
                    enemy.update(self.level.tiles, self.level)
                else:
                    enemy.update(self.level.tiles)
                
            for powerup in self.level.powerups:
                powerup.update(self.level.tiles)
                
            self.level.projectiles.update(self.level.tiles)
            self.level.enemy_projectiles.update(self.level.tiles)
            
            for player in active_players:
                hit_proj = pygame.sprite.spritecollideany(player, self.level.enemy_projectiles)
                if hit_proj:
                    if hit_proj.is_fire:
                        self.handle_damage(player)
                    else:
                        player.frozen_timer = 180
                    hit_proj.kill()
            
            for proj in self.level.projectiles:
                hit_enemies = pygame.sprite.spritecollide(proj, self.level.enemies, False)
                for enemy in hit_enemies:
                    if proj.is_fire:
                        if type(enemy).__name__ == "Boss":
                            enemy.hp -= 1
                            if enemy.hp <= 0:
                                enemy.state = "DEFEATED"
                                enemy.dead = True
                                self.state = "WIN"
                        else:
                            enemy.kill()
                        self.score += 20
                    else:
                        if hasattr(enemy, "frozen_timer"):
                            enemy.frozen_timer = 180
                    proj.kill()
                    break
            
            for player in active_players:
                # Check collisions with hazards
                hit_hazard = pygame.sprite.spritecollideany(player, self.level.hazards)
                if player.rect.top > self.level.height or player.rect.bottom < 0:
                    self.handle_damage(player)
                elif hit_hazard:
                    self.handle_damage(player)
                    
                # Check collisions with enemies
                hit_enemies = pygame.sprite.spritecollide(player, self.level.enemies, False)
                for enemy in hit_enemies:
                    if getattr(enemy, 'state', None) == "DEFEATED":
                        continue
                        
                    is_falling_down = not player.is_flipped and player.vel_y > 0
                    is_falling_up = player.is_flipped and player.vel_y < 0
                    
                    if player.invincible_timer > 0:
                        if type(enemy).__name__ == "Boss":
                            enemy.hp -= 1
                            if enemy.hp <= 0:
                                enemy.state = "DEFEATED"
                                enemy.dead = True
                                self.state = "WIN"
                        else:
                            enemy.kill()
                        self.score += 20
                        continue
                    
                    # Check if player is relatively above/below the enemy for a stomp
                    if is_falling_down and player.rect.bottom < enemy.rect.bottom:
                        if hasattr(enemy, 'stomp'):
                            if not enemy.stomp():
                                self.handle_damage(player)
                        else:
                            enemy.kill()
                        player.vel_y = JUMP_SPEED * 0.8
                        self.score += 10
                    elif is_falling_up and player.rect.top > enemy.rect.top:
                        if hasattr(enemy, 'stomp'):
                            if not enemy.stomp():
                                self.handle_damage(player)
                        else:
                            enemy.kill()
                        player.vel_y = -JUMP_SPEED * 0.8
                        self.score += 10
                    else:
                        if hasattr(enemy, 'kick') and enemy.state == "SHELL_IDLE":
                            enemy.kick(player.rect.centerx)
                            player.vel_y = JUMP_SPEED * 0.4
                        else:
                            if type(enemy).__name__ == "Boss":
                                self.handle_damage(player)
                            else:
                                self.handle_damage(player)
                            
            # Check for Boss death
            for enemy in self.level.enemies:
                if hasattr(enemy, 'dead') and getattr(enemy, 'hp', 1) <= 0:
                    if type(enemy).__name__ == "Boss":
                        self.state = "WIN"
                        
            # Armored Enemy shell hitting other enemies
            for enemy in self.level.enemies:
                if hasattr(enemy, 'state') and enemy.state == "SHELL_ROLLING":
                    hit_other = pygame.sprite.spritecollide(enemy, self.level.enemies, False)
                    for other in hit_other:
                        if other != enemy:
                            if type(other).__name__ == "Boss":
                                other.hp -= 1
                                if other.hp <= 0:
                                    other.state = "DEFEATED"
                                    other.dead = True
                                    self.state = "WIN"
                            else:
                                other.kill()
                            self.score += 20
                        
            for player in active_players:
                # Powerups
                powerups_hit = pygame.sprite.spritecollide(player, self.level.powerups, True)
                for p in powerups_hit:
                    if p.power_type == "grow":
                        player.grow()
                    elif p.power_type == "star":
                        player.invincible_timer = 600 # 10 seconds at 60 FPS
                    elif p.power_type == "fire":
                        player.set_state("Fire")
                    elif p.power_type == "ice":
                        player.set_state("Ice")
                    self.score += 50
                    
                # Crystals
                crystals_hit = pygame.sprite.spritecollide(player, self.level.crystals, True)
                for c in crystals_hit:
                    self.score += 1
                    self.total_crystals += 1
                    self.save_game()
                    if self.score % 100 == 0 and self.score > 0:
                        self.lives += 1
                
                # Portal
                if pygame.sprite.spritecollideany(player, self.level.portals):
                    self.current_level_idx += 1
                    if self.current_level_idx < len(self.level_files):
                        self.load_level(carry_over_state=True)
                        if getattr(self, "story_text", None):
                            self.state = "STORY"
                    else:
                        self.state = "WIN"
            
            if len(active_players) > 0:
                mid_x = sum(p.rect.centerx for p in active_players) / len(active_players)
                mid_y = sum(p.rect.centery for p in active_players) / len(active_players)
                class DummyTarget:
                    pass
                target = DummyTarget()
                target.rect = pygame.Rect(0, 0, 1, 1)
                target.rect.center = (mid_x, mid_y)
                self.camera.update(target)

    def draw_grass_background(self):
        self.screen.fill((135, 206, 235)) # Sky blue
        cam_x = getattr(self.camera, "camera", pygame.Rect(0,0,0,0)).x
        # Draw hills
        pygame.draw.ellipse(self.screen, (34, 139, 34), ((cam_x * 0.2) % SCREEN_WIDTH - 100, SCREEN_HEIGHT - 300, 400, 400))
        pygame.draw.ellipse(self.screen, (0, 100, 0), ((cam_x * 0.3 + 300) % SCREEN_WIDTH - 100, SCREEN_HEIGHT - 200, 500, 300))

    def draw_castle_background(self):
        self.screen.fill((50, 0, 0)) # Dark red
        cam_x = getattr(self.camera, "camera", pygame.Rect(0,0,0,0)).x
        import random
        random.seed(1)
        for i in range(10):
            x = (i * 200 + (cam_x * 0.5)) % (SCREEN_WIDTH + 200) - 100
            pygame.draw.rect(self.screen, (80, 20, 20), (x, 100, 100, SCREEN_HEIGHT))

    def draw_jungle_background(self):
        # Draw dark green canopy and trunks
        self.screen.fill((20, 50, 20))
        cam_x = getattr(self.camera, "camera", pygame.Rect(0,0,0,0)).x
        import random
        random.seed(42)
        for i in range(20):
            # Parallax trunks
            x = (i * 150 + (cam_x * 0.5)) % (SCREEN_WIDTH + 150) - 75
            w = random.randint(30, 80)
            pygame.draw.rect(self.screen, (30, 70, 30), (x, 0, w, SCREEN_HEIGHT))

    def draw_space_background(self):
        # Draw twinkling stars
        import random
        random.seed(42) # Consistent stars
        for i in range(100):
            x = (random.randint(0, 12000) + (self.camera.camera.x * 0.1)) % 12000
            y = random.randint(0, SCREEN_HEIGHT)
            if -50 < x < SCREEN_WIDTH + 50:
                color_val = random.randint(150, 255)
                pygame.draw.circle(self.screen, (color_val, color_val, color_val), (int(x), y), random.randint(1, 2))
                
        # Draw distant planets
        for i in range(5):
            px = (i * 2000 + 500 + (self.camera.camera.x * 0.05)) % 12000
            py = 100 + (i % 3) * 150
            if -200 < px < SCREEN_WIDTH + 200:
                colors = [(200, 100, 100), (100, 200, 100), (100, 100, 250), (250, 200, 100), (200, 100, 250)]
                pygame.draw.circle(self.screen, colors[i % len(colors)], (int(px), py), 60)
                # Draw ring
                pygame.draw.ellipse(self.screen, (150, 150, 150), (int(px) - 100, py - 20, 200, 40), 4)

    def draw(self):
        if self.state == "START":
            self.screen.fill(BG_COLOR)
            
            title_font = pygame.font.SysFont(None, 72)
            title_surf = title_font.render("GRAVITY SHIFT", True, TEXT_COLOR)
            title_rect = title_surf.get_rect(center=(SCREEN_WIDTH/2, SCREEN_HEIGHT/4))
            self.screen.blit(title_surf, title_rect)
            
            font = pygame.font.SysFont(None, 36)
            small_font = pygame.font.SysFont(None, 24)
            
            # Level Selection
            if getattr(self, "menu_selection", -1) == -1:
                lvl_text = "Mode: Full Campaign"
            else:
                filepath = self.level_files[self.menu_selection]
                if "mystery" in filepath:
                    lvl_text = "Mode: Mystery Level"
                elif "level12" in filepath:
                    lvl_text = "Mode: Boss Level"
                else:
                    lvl_text = f"Mode: Start at Level {self.menu_selection + 1}"
            lvl_surf = font.render(lvl_text, True, TEXT_COLOR)
            self.screen.blit(lvl_surf, lvl_surf.get_rect(center=(SCREEN_WIDTH/2, SCREEN_HEIGHT/2 - 70)))
            
            # Player Selection
            p_text = f"Players: {self.num_players} (Press '1' or '2' to change)"
            p_surf = font.render(p_text, True, (255, 255, 100))
            self.screen.blit(p_surf, p_surf.get_rect(center=(SCREEN_WIDTH/2, SCREEN_HEIGHT/2 - 30)))
            
            # Powerup Selection
            start_x = SCREEN_WIDTH/2 - 120
            y = SCREEN_HEIGHT/2 + 100
            
            for i, p_name in enumerate(self.powerups):
                if p_name == "Small":
                    img = Assets.get_player_image(False, "Small")
                elif p_name == "Big":
                    img = Assets.get_mushroom_image()
                elif p_name == "Fire":
                    img = Assets.get_fire_flower_image()
                elif p_name == "Ice":
                    img = Assets.get_ice_flower_image()
                elif p_name == "Star":
                    img = Assets.get_star_image()
                elif p_name == "AntiGrav":
                    img = Assets.get_antigrav_image()
                else:
                    img = Assets.get_player_image(False, "Small")
                    
                scaled_img = pygame.transform.scale(img, (img.get_width() * 2, img.get_height() * 2))
                x = start_x + i * 80
                rect = scaled_img.get_rect(center=(x, y))
                
                if i == self.powerup_selection:
                    pygame.draw.rect(self.screen, (255, 255, 0), rect.inflate(20, 20), 3)
                    
                self.screen.blit(scaled_img, rect)
                
            start_surf = font.render("Press SPACE to Start | Press S for Shop", True, (50, 255, 50))
            self.screen.blit(start_surf, start_surf.get_rect(center=(SCREEN_WIDTH/2, SCREEN_HEIGHT - 60)))
            
        elif self.state == "SHOP":
            self.screen.fill((10, 10, 30))
            font = pygame.font.SysFont(None, 64)
            small_font = pygame.font.SysFont(None, 48)
            
            title = font.render(f"SHOP - Crystals: {self.total_crystals}", True, (255, 255, 0))
            self.screen.blit(title, title.get_rect(center=(SCREEN_WIDTH/2, 80)))
            
            start_y = 150
            half_len = len(self.shop_items) // 2 + len(self.shop_items) % 2
            for i, item in enumerate(self.shop_items):
                col = 0 if i < half_len else 1
                row_idx = i if i < half_len else i - half_len
                
                x_center = SCREEN_WIDTH/4 if col == 0 else 3*SCREEN_WIDTH/4
                y_pos = start_y + row_idx * 45
                
                color = (255, 255, 255)
                if item["type"] == "header":
                    text = small_font.render(item["name"], True, (150, 200, 255))
                    self.screen.blit(text, text.get_rect(center=(x_center, y_pos)))
                    continue
                    
                status = f"Cost: {item.get('cost', 0)}"
                if item["type"] == "character":
                    if item["name"] in self.unlocked_characters:
                        status = "UNLOCKED"
                        color = (100, 255, 100) if self.current_character == item["name"] else (200, 200, 200)
                elif item["type"] == "powerup":
                    if item["name"] in self.unlocked_powerups:
                        status = "UNLOCKED"
                        color = (200, 200, 200)
                elif item["type"] == "level":
                    if item.get("filepath") in getattr(self, "unlocked_levels", []):
                        status = "UNLOCKED"
                        color = (200, 200, 200)
                elif item["type"] == "theme":
                    if item["name"] in getattr(self, "unlocked_themes", ["planet"]):
                        status = "UNLOCKED"
                        color = (100, 255, 100) if getattr(self, "current_theme", "planet") == item["name"] else (200, 200, 200)
                        
                box_width = SCREEN_WIDTH/2 - 40
                if i == self.shop_selection:
                    color = (255, 255, 0)
                    bg_rect = pygame.Rect(0, 0, box_width, 40)
                    bg_rect.center = (x_center, y_pos)
                    pygame.draw.rect(self.screen, (60, 60, 80), bg_rect, border_radius=5)
                    pygame.draw.rect(self.screen, (255, 255, 0), bg_rect, 2, border_radius=5)
                
                # Draw name on the left, status/cost on the right
                name_text = small_font.render(item['name'], True, color)
                status_text = small_font.render(status, True, color if status == "UNLOCKED" else (255, 200, 100))
                
                self.screen.blit(name_text, name_text.get_rect(midleft=(x_center - box_width/2 + 20, y_pos)))
                self.screen.blit(status_text, status_text.get_rect(midright=(x_center + box_width/2 - 20, y_pos)))
                
        elif self.state in ("PLAYING", "PAUSED"):
            self.screen.fill(BG_COLOR)
            lvl_theme = getattr(self.level, "theme", "planet")
            if lvl_theme == "jungle":
                self.draw_jungle_background()
            elif lvl_theme == "grass":
                self.draw_grass_background()
            elif lvl_theme == "castle":
                self.draw_castle_background()
            else:
                self.draw_space_background()
            self.level.draw(self.screen, self.camera)
            current_file = self.level_files[self.current_level_idx]
            if "level6" in current_file or "level12" in current_file:
                level_text = "BOSS LEVEL"
            elif "mystery" in current_file:
                level_text = "Mystery"
            else:
                level_text = f"Level: {self.current_level_idx + 1}"
            self.ui.draw_hud(self.score, self.lives, level_text)
            
            for enemy in self.level.enemies:
                if (type(enemy).__name__ == "Boss" or type(enemy).__name__ == "HardBoss") and enemy.state != "DEFEATED":
                    hp_rect = pygame.Rect(0, 0, 100, 10)
                    hp_rect.centerx = enemy.rect.centerx
                    hp_rect.bottom = enemy.rect.top - 10
                    hp_rect = self.camera.apply_rect(hp_rect)
                    pygame.draw.rect(self.screen, (255, 0, 0), hp_rect)
                    pygame.draw.rect(self.screen, (0, 255, 0), pygame.Rect(hp_rect.left, hp_rect.top, 100 * max(0, enemy.hp) / 30, 10))
                    
            if self.state == "PAUSED":
                overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
                overlay.fill((0, 0, 0, 128))
                self.screen.blit(overlay, (0, 0))
                font = pygame.font.SysFont(None, 64)
                small_font = pygame.font.SysFont(None, 48)
                pause_text = font.render("PAUSED", True, (255, 255, 255))
                sub_text = small_font.render("Press P or ESC to Resume | Q to Return to Title", True, (200, 200, 200))
                self.screen.blit(pause_text, pause_text.get_rect(center=(SCREEN_WIDTH/2, SCREEN_HEIGHT/2 - 30)))
                self.screen.blit(sub_text, sub_text.get_rect(center=(SCREEN_WIDTH/2, SCREEN_HEIGHT/2 + 30)))
                
        elif self.state == "STORY":
            self.screen.fill((0, 0, 0))
            font = pygame.font.SysFont(None, 48)
            small_font = pygame.font.SysFont(None, 36)
            
            words = getattr(self, "story_text", "").split(' ')
            lines = []
            current_line = []
            for word in words:
                current_line.append(word)
                if font.size(' '.join(current_line))[0] > SCREEN_WIDTH - 100:
                    current_line.pop()
                    lines.append(' '.join(current_line))
                    current_line = [word]
            if current_line:
                lines.append(' '.join(current_line))
                
            y_offset = SCREEN_HEIGHT/2 - (len(lines) * 50) / 2
            for i, line in enumerate(lines):
                text_surf = font.render(line, True, (255, 255, 255))
                self.screen.blit(text_surf, text_surf.get_rect(center=(SCREEN_WIDTH/2, y_offset + i * 50)))
                
            prompt_surf = small_font.render("Press SPACE to Continue", True, (150, 150, 150))
            self.screen.blit(prompt_surf, prompt_surf.get_rect(center=(SCREEN_WIDTH/2, SCREEN_HEIGHT - 60)))
            
        elif self.state == "GAME_OVER":
            self.ui.draw_screen("GAME OVER", "Press 'R' to return to title")
        elif self.state == "WIN":
            self.ui.draw_screen("YOU DEFEATED THE KING!", f"Total Crystals: {self.score} - Press 'R' to restart")
            
        pygame.display.flip()

    def run(self):
        while True:
            self.events()
            self.update()
            self.draw()
            self.clock.tick(FPS)

if __name__ == "__main__":
    game = Game()
    game.run()
