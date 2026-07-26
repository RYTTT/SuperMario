import pygame
import json
from .settings import *
from .assets import Assets
from .player import Player
from .enemy import Enemy, ArmoredEnemy, Boss, FlyingEnemy, HardBoss
from .collectibles import Crystal, Portal, PowerUp
from .projectile import Projectile

import random
class Tile(pygame.sprite.Sprite):
    def __init__(self, x, y, type_id, level=None, theme="castle"):
        super().__init__()
        self.type_id = type_id # 1: solid, 2: floor spike, 3: ceiling spike, 4: breakable, 5: item
        self.theme = theme
        self.image = Assets.get_tile_image(type_id, theme=theme)
        self.rect = self.image.get_rect(topleft=(x, y))
        self.original_y = y
        self.bounce_timer = 0
        self.level = level

    def update(self):
        if self.bounce_timer > 0:
            self.bounce_timer -= 1
            if self.bounce_timer > 5:
                self.rect.y -= 2
            else:
                self.rect.y += 2
            if self.bounce_timer == 0:
                self.rect.y = self.original_y

    def bump(self, player_state):
        if self.bounce_timer > 0 or self.type_id not in (4, 5, 6):
            return
            
        self.bounce_timer = 10
        if self.type_id == 4:
            if random.random() < 0.20: # 20% chance to be a secret question block
                if self.level:
                    power_type = random.choice(["grow", "fire", "ice", "star"])
                    powerup = PowerUp(self.rect.x, self.rect.y - TILE_SIZE, power_type)
                    self.level.powerups.add(powerup)
                self.type_id = 1
                self.image = Assets.get_tile_image(1, theme=self.theme)
            elif player_state in ("Big", "Fire", "Ice"):
                self.kill() # Break the block
        elif self.type_id in (5, 6):
            if self.level:
                if random.random() < 0.3: # 30% chance to drop 5-10 crystals
                    num_crystals = random.randint(5, 10)
                    for _ in range(num_crystals):
                        cx = self.rect.x + random.randint(-TILE_SIZE//2, TILE_SIZE//2)
                        cy = self.rect.y - TILE_SIZE + random.randint(-TILE_SIZE//2, 0)
                        crystal = Crystal(cx, cy)
                        self.level.crystals.add(crystal)
                else:
                    power_type = random.choice(["grow", "fire", "ice", "star"])
                    powerup = PowerUp(self.rect.x, self.rect.y - TILE_SIZE, power_type)
                    self.level.powerups.add(powerup)
            self.type_id = 1
            self.image = Assets.get_tile_image(1, theme=self.theme)

class Level:
    def __init__(self, filepath, theme="castle", num_players=1):
        self.num_players = num_players
        self.tiles = pygame.sprite.Group()
        self.hazards = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.crystals = pygame.sprite.Group()
        self.portals = pygame.sprite.Group()
        self.powerups = pygame.sprite.Group()
        self.projectiles = pygame.sprite.Group()
        self.enemy_projectiles = pygame.sprite.Group()
        self.decorations = pygame.sprite.Group()
        self.warp_entrances = []
        self.warp_exits = []
        self.players = []
        
        self.width = 0
        self.height = 0
        self.theme = theme

        self.load_level(filepath)

    def load_level(self, filepath):
        with open(filepath, 'r') as f:
            data = json.load(f)
            
        map_data = data['map']
        self.height = len(map_data) * TILE_SIZE
        self.width = len(map_data[0]) * TILE_SIZE if self.height > 0 else 0

        for row_index, row in enumerate(map_data):
            for col_index, cell in enumerate(row):
                x = col_index * TILE_SIZE
                y = row_index * TILE_SIZE
                
                if cell == '1': # Solid wall/floor
                    tile = Tile(x, y, 1, self, self.theme)
                    self.tiles.add(tile)
                elif cell == '2': # Spike (floor)
                    hazard = Tile(x, y, 2, self, self.theme)
                    self.hazards.add(hazard)
                elif cell == '3': # Spike (ceiling)
                    hazard = Tile(x, y, 3, self, self.theme)
                    self.hazards.add(hazard)
                elif cell == '4' or cell == 'B': # Breakable block
                    tile = Tile(x, y, 4, self, self.theme)
                    self.tiles.add(tile)
                elif cell == '5' or cell == '?': # Item block
                    tile = Tile(x, y, 5, self, self.theme)
                    self.tiles.add(tile)
                elif cell == '*': # Star block
                    tile = Tile(x, y, 6, self, self.theme)
                    self.tiles.add(tile)
                elif cell == 'W': # Warp Entrance Pipe
                    tile = Tile(x, y, 7, self, self.theme)
                    self.tiles.add(tile)
                    self.warp_entrances.append(tile)
                elif cell == 'w': # Warp Exit Pipe
                    tile = Tile(x, y, 7, self, self.theme)
                    self.tiles.add(tile)
                    self.warp_exits.append(tile)
                elif cell == 'M': # Bush decoration
                    bush = pygame.sprite.Sprite()
                    bush.image = Assets.get_bush_image()
                    bush.rect = bush.image.get_rect(topleft=(x, y))
                    self.decorations.add(bush)
                elif cell == 'P': # Player start
                    p1 = Player(x, y, "WASD", 1)
                    self.players = [p1]
                    if getattr(self, "num_players", 1) == 2:
                        p2 = Player(x + TILE_SIZE, y, "ARROWS", 2)
                        self.players.append(p2)
                elif cell == 'E': # Enemy
                    enemy = Enemy(x, y, self.theme)
                    self.enemies.add(enemy)
                elif cell == 'A': # Armored Enemy
                    enemy = ArmoredEnemy(x, y, self.theme)
                    self.enemies.add(enemy)
                elif cell == 'F': # Flying Enemy
                    enemy = FlyingEnemy(x, y, self.theme)
                    self.enemies.add(enemy)
                elif cell == 'Z': # Boss
                    enemy = Boss(x, y, self.theme)
                    self.enemies.add(enemy)
                elif cell == 'X': # Hard Boss
                    enemy = HardBoss(x, y, self.theme)
                    self.enemies.add(enemy)
                elif cell == 'C': # Crystal
                    crystal = Crystal(x, y)
                    self.crystals.add(crystal)
                elif cell == 'G': # Goal/Portal
                    portal = Portal(x, y)
                    self.portals.add(portal)

    def spawn_projectile(self, player):
        proj = Projectile(player.rect.centerx, player.rect.centery, 
                          is_fire=(player.state == "Fire"), 
                          is_flipped=player.is_flipped, 
                          facing_right=player.facing_right)
        self.projectiles.add(proj)

    def draw(self, surface, camera):
        for decor in self.decorations:
            surface.blit(decor.image, camera.apply(decor))
        for tile in self.tiles:
            surface.blit(tile.image, camera.apply(tile))
        for hazard in self.hazards:
            surface.blit(hazard.image, camera.apply(hazard))
        for portal in self.portals:
            surface.blit(portal.image, camera.apply(portal))
        for crystal in self.crystals:
            surface.blit(crystal.image, camera.apply(crystal))
        for powerup in self.powerups:
            surface.blit(powerup.image, camera.apply(powerup))
        for projectile in self.projectiles:
            surface.blit(projectile.image, camera.apply(projectile))
        for proj in self.enemy_projectiles:
            surface.blit(proj.image, camera.apply(proj))
        for enemy in self.enemies:
            surface.blit(enemy.image, camera.apply(enemy))
            if getattr(enemy, 'frozen_timer', 0) > 0:
                ice_rect = camera.apply(enemy)
                w, h = ice_rect.width, ice_rect.height
                ice_surf = pygame.Surface((w, h), pygame.SRCALPHA)
                
                # Base ice color
                ice_surf.fill((150, 220, 255, 130))
                import pygame as pg
                
                # Inner darker shading (bottom and right)
                pg.draw.polygon(ice_surf, (50, 150, 200, 150), [(0, h), (w, h), (w, 0), (w-5, 5), (w-5, h-5), (5, h-5)])
                
                # Bright highlights (top and left)
                pg.draw.polygon(ice_surf, (255, 255, 255, 200), [(0, 0), (w, 0), (w-5, 5), (5, 5), (5, h-5), (0, h)])
                
                # Diagonal glare lines
                pg.draw.line(ice_surf, (255, 255, 255, 180), (5, h//2), (w//2, 5), 2)
                pg.draw.line(ice_surf, (255, 255, 255, 120), (10, h-10), (w-10, 10), 4)
                
                # Frosty border
                pg.draw.rect(ice_surf, (220, 240, 255, 255), ice_surf.get_rect(), 2)
                
                surface.blit(ice_surf, ice_rect.topleft)
        
        for player in self.players:
            if not player.dead:
                if player.invincible_timer > 0:
                    if (player.invincible_timer // 5) % 2 == 0:
                        surface.blit(player.image, camera.apply(player))
                else:
                    surface.blit(player.image, camera.apply(player))
