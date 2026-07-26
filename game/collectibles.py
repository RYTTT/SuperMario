import pygame
from .settings import *
from .assets import Assets

class Crystal(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = Assets.get_crystal_image()
        # center the crystal in the tile
        self.rect = self.image.get_rect(center=(x + TILE_SIZE//2, y + TILE_SIZE//2))

class Portal(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = Assets.get_portal_image()
        self.rect = self.image.get_rect(topleft=(x, y))

class PowerUp(pygame.sprite.Sprite):
    def __init__(self, x, y, power_type="grow"):
        super().__init__()
        self.power_type = power_type
        if power_type == "grow":
            self.image = Assets.get_mushroom_image()
            self.vel_x = 2
        elif power_type == "star":
            self.image = Assets.get_star_image()
            self.vel_x = 3 # Stars move faster and maybe bounce?
        elif power_type == "fire":
            self.image = Assets.get_fire_flower_image()
            self.vel_x = 0 # Flowers stay still
        elif power_type == "ice":
            self.image = Assets.get_ice_flower_image()
            self.vel_x = 0 # Flowers stay still
            
        self.rect = self.image.get_rect(topleft=(x + 4, y + 4))
        self.vel_y = 0
        self.bounce_timer = 0

    def update(self, tiles):
        self.vel_y += GRAVITY
        if self.vel_y > MAX_FALL_SPEED:
            self.vel_y = MAX_FALL_SPEED

        self.rect.x += self.vel_x
        for tile in tiles:
            if tile.rect.colliderect(self.rect):
                if self.vel_x > 0:
                    self.rect.right = tile.rect.left
                elif self.vel_x < 0:
                    self.rect.left = tile.rect.right
                self.vel_x *= -1
                break

        self.rect.y += self.vel_y
        for tile in tiles:
            if tile.rect.colliderect(self.rect):
                if self.vel_y > 0:
                    self.rect.bottom = tile.rect.top
                    if self.power_type == "star":
                        self.vel_y = -10 # Bouncing star
                    else:
                        self.vel_y = 0
                elif self.vel_y < 0:
                    self.rect.top = tile.rect.bottom
                    self.vel_y = 0
