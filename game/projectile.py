import pygame
from .settings import *

class Projectile(pygame.sprite.Sprite):
    def __init__(self, x, y, is_fire, is_flipped, facing_right):
        super().__init__()
        self.is_fire = is_fire
        self.is_flipped = is_flipped
        
        from .assets import Assets
        if is_fire:
            self.image = Assets.get_fireball_image()
        else:
            self.image = Assets.get_iceball_image()
            
        self.rect = self.image.get_rect(center=(x, y))
        self.vel_x = 8 if facing_right else -8
        self.vel_y = 0
        self.bounces = 0

    def update(self, tiles):
        # Apply gravity
        if self.is_flipped:
            self.vel_y -= GRAVITY * 1.5
            if self.vel_y < -MAX_FALL_SPEED:
                self.vel_y = -MAX_FALL_SPEED
        else:
            self.vel_y += GRAVITY * 1.5
            if self.vel_y > MAX_FALL_SPEED:
                self.vel_y = MAX_FALL_SPEED

        # Horizontal movement
        self.rect.x += self.vel_x
        for tile in tiles:
            if tile.rect.colliderect(self.rect):
                self.kill() # Destroy if hits wall horizontally
                return

        # Vertical movement (bouncing)
        self.rect.y += self.vel_y
        for tile in tiles:
            if tile.rect.colliderect(self.rect):
                if self.vel_y > 0:
                    self.rect.bottom = tile.rect.top
                    self.vel_y = -6 # Bounce up
                elif self.vel_y < 0:
                    self.rect.top = tile.rect.bottom
                    self.vel_y = 6 # Bounce down
                self.bounces += 1
                if self.bounces > 4: # Die after 4 bounces
                    self.kill()
