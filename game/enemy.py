import pygame
from .settings import *
from .assets import Assets

class Enemy(pygame.sprite.Sprite):
    def __init__(self, x, y, theme="planet"):
        super().__init__()
        self.image = Assets.get_enemy_image(theme)
        self.rect = self.image.get_rect(topleft=(x + 2, y + 8)) # Align to bottom
        self.vel_x = -2 # Starts moving left
        self.vel_y = 0
        self.frozen_timer = 0

    def update(self, tiles):
        if self.frozen_timer > 0:
            self.frozen_timer -= 1
            return
            
        self.vel_y += GRAVITY
        if self.vel_y > MAX_FALL_SPEED:
            self.vel_y = MAX_FALL_SPEED

        # Move X
        self.rect.x += self.vel_x
        for tile in tiles:
            if tile.rect.colliderect(self.rect):
                if self.vel_x > 0:
                    self.rect.right = tile.rect.left
                elif self.vel_x < 0:
                    self.rect.left = tile.rect.right
                self.vel_x *= -1 # reverse direction
                break
        
        # Check if about to fall off ledge
        test_rect = self.rect.copy()
        test_rect.y += 2
        test_rect.x += self.vel_x * 10
        has_support = False
        for tile in tiles:
            if tile.rect.colliderect(test_rect):
                has_support = True
                break
        if not has_support:
            self.vel_x *= -1

        # Move Y
        self.rect.y += self.vel_y
        for tile in tiles:
            if tile.rect.colliderect(self.rect):
                if self.vel_y > 0:
                    self.rect.bottom = tile.rect.top
                    self.vel_y = 0
                elif self.vel_y < 0:
                    self.rect.top = tile.rect.bottom
                    self.vel_y = 0

class ArmoredEnemy(pygame.sprite.Sprite):
    def __init__(self, x, y, theme="planet"):
        super().__init__()
        self.state = "WALKING" # WALKING, SHELL_IDLE, SHELL_ROLLING
        self.image_walk = Assets.get_armored_enemy_image(False, theme)
        self.image_shell = Assets.get_armored_enemy_image(True, theme)
        self.image = self.image_walk
        self.rect = self.image.get_rect(topleft=(x + 2, y + 8))
        self.vel_x = -2
        self.vel_y = 0
        self.frozen_timer = 0

    def stomp(self):
        if self.state == "WALKING":
            self.state = "SHELL_IDLE"
            self.image = self.image_shell
            self.vel_x = 0
            old_bottom = self.rect.bottom
            old_centerx = self.rect.centerx
            self.rect = self.image.get_rect()
            self.rect.bottom = old_bottom
            self.rect.centerx = old_centerx
            return True 
        elif self.state == "SHELL_ROLLING":
            self.state = "SHELL_IDLE"
            self.vel_x = 0
            return True
        return False

    def kick(self, player_x):
        if self.state == "SHELL_IDLE":
            self.state = "SHELL_ROLLING"
            if player_x < self.rect.centerx:
                self.vel_x = 8
            else:
                self.vel_x = -8

    def update(self, tiles):
        if self.frozen_timer > 0:
            self.frozen_timer -= 1
            return
            
        self.vel_y += GRAVITY
        if self.vel_y > MAX_FALL_SPEED:
            self.vel_y = MAX_FALL_SPEED

        # Move X
        self.rect.x += self.vel_x
        for tile in tiles:
            if tile.rect.colliderect(self.rect):
                if self.vel_x > 0:
                    self.rect.right = tile.rect.left
                elif self.vel_x < 0:
                    self.rect.left = tile.rect.right
                self.vel_x *= -1 
                break
        
        # Check ledge only if WALKING
        if self.state == "WALKING":
            test_rect = self.rect.copy()
            test_rect.y += 2
            test_rect.x += self.vel_x * 10
            has_support = False
            for tile in tiles:
                if tile.rect.colliderect(test_rect):
                    has_support = True
                    break
            if not has_support:
                self.vel_x *= -1

        # Move Y
        self.rect.y += self.vel_y
        for tile in tiles:
            if tile.rect.colliderect(self.rect):
                if self.vel_y > 0:
                    self.rect.bottom = tile.rect.top
                    self.vel_y = 0
                elif self.vel_y < 0:
                    self.rect.top = tile.rect.bottom
                    self.vel_y = 0

class Boss(pygame.sprite.Sprite):
    def __init__(self, x, y, theme="planet"):
        super().__init__()
        self.hp = 30
        self.state = "WALKING" # WALKING, SHELL_SLIDING, DEFEATED
        self.image_walk = Assets.get_boss_image(False, theme)
        self.image_shell = Assets.get_boss_image(True, theme)
        self.image = self.image_walk
        self.rect = self.image.get_rect(bottomleft=(x, y + TILE_SIZE))
        self.vel_x = -2
        self.vel_y = 0
        self.timer = 0
        self.dead = False
        self.frozen_timer = 0
        self.shoot_timer = 600

    def update(self, tiles, level=None):
        if self.state == "DEFEATED":
            return
        if self.frozen_timer > 0:
            self.frozen_timer -= 1
            return

        self.vel_y += GRAVITY
        if self.vel_y > MAX_FALL_SPEED:
            self.vel_y = MAX_FALL_SPEED

        if self.state == "SHELL_SLIDING":
            self.timer -= 1
            if self.timer <= 0:
                self.state = "WALKING"
                self.image = self.image_walk
                # Adjust rect bottom
                old_bottom = self.rect.bottom
                self.rect = self.image.get_rect(centerx=self.rect.centerx)
                self.rect.bottom = old_bottom
                self.vel_x = -2 if self.vel_x < 0 else 2

        self.rect.x += self.vel_x
        for tile in tiles:
            if tile.rect.colliderect(self.rect):
                if self.vel_x > 0:
                    self.rect.right = tile.rect.left
                elif self.vel_x < 0:
                    self.rect.left = tile.rect.right
                self.vel_x *= -1

        self.rect.y += self.vel_y
        for tile in tiles:
            if tile.rect.colliderect(self.rect):
                if self.vel_y > 0:
                    self.rect.bottom = tile.rect.top
                    self.vel_y = 0
                elif self.vel_y < 0:
                    self.rect.top = tile.rect.bottom
                    self.vel_y = 0

        # Boss shooting logic
        if level and self.state != "DEFEATED":
            self.shoot_timer -= 1
            if self.shoot_timer <= 0:
                self.shoot_timer = 600 # 10 seconds at 60 fps
                import random
                import math
                
                target_player = None
                min_dist = float('inf')
                for p in level.players:
                    if not p.dead:
                        d = math.hypot(p.rect.centerx - self.rect.centerx, p.rect.centery - self.rect.centery)
                        if d < min_dist:
                            min_dist = d
                            target_player = p
                
                if target_player:
                    dx = target_player.rect.centerx - self.rect.centerx
                    dy = target_player.rect.centery - self.rect.centery
                    base_angle = math.atan2(dy, dx)
                else:
                    base_angle = 0 if self.vel_x > 0 else math.pi
                
                # Multishot: 5 projectiles spread out
                for offset in [-0.4, -0.2, 0, 0.2, 0.4]:
                    is_fire = random.choice([True, False])
                    angle = base_angle + offset
                    vx = math.cos(angle) * 7
                    vy = math.sin(angle) * 7
                    proj = BossProjectile(self.rect.centerx, self.rect.centery, is_fire, vx, vy)
                    level.enemy_projectiles.add(proj)

    def stomp(self):
        if self.state == "WALKING":
            self.hp -= 1
            if self.hp <= 0:
                self.state = "DEFEATED"
                self.dead = True
            else:
                self.state = "SHELL_SLIDING"
                self.image = self.image_shell
                old_bottom = self.rect.bottom
                self.rect = self.image.get_rect(centerx=self.rect.centerx)
                self.rect.bottom = old_bottom
                self.timer = 180 # 3 seconds
                self.vel_x = 10 if self.vel_x > 0 else -10
            return True
        return False

class HardBoss(Boss):
    def __init__(self, x, y, theme="planet"):
        super().__init__(x, y, theme)
        self.image_walk = Assets.get_hard_boss_image(is_shell=False, theme=theme)
        self.image_shell = Assets.get_hard_boss_image(is_shell=True, theme=theme)
        self.image = self.image_walk
        self.hp = 5 # More HP
        self.vel_x = -5 # Faster
        self.shoot_timer = 300 # Shoots twice as often

    def update(self, tiles, level=None):
        if self.state == "DEFEATED":
            return
        if self.frozen_timer > 0:
            self.frozen_timer -= 1
            return

        self.vel_y += GRAVITY
        if self.vel_y > MAX_FALL_SPEED:
            self.vel_y = MAX_FALL_SPEED

        if self.state == "SHELL_SLIDING":
            self.timer -= 1
            if self.timer <= 0:
                self.state = "WALKING"
                self.image = self.image_walk
                old_bottom = self.rect.bottom
                self.rect = self.image.get_rect(centerx=self.rect.centerx)
                self.rect.bottom = old_bottom
                self.vel_x = -5 if self.vel_x < 0 else 5

        self.rect.x += self.vel_x
        for tile in tiles:
            if tile.rect.colliderect(self.rect):
                if self.vel_x > 0:
                    self.rect.right = tile.rect.left
                elif self.vel_x < 0:
                    self.rect.left = tile.rect.right
                self.vel_x *= -1

        self.rect.y += self.vel_y
        for tile in tiles:
            if tile.rect.colliderect(self.rect):
                if self.vel_y > 0:
                    self.rect.bottom = tile.rect.top
                    self.vel_y = 0
                elif self.vel_y < 0:
                    self.rect.top = tile.rect.bottom
                    self.vel_y = 0

        # HardBoss shooting logic: 8 projectiles in a circle
        if level and self.state != "DEFEATED":
            self.shoot_timer -= 1
            if self.shoot_timer <= 0:
                self.shoot_timer = 300 # 5 seconds
                import random
                import math
                
                # Shoot in 8 directions
                for i in range(8):
                    is_fire = random.choice([True, False])
                    angle = i * (math.pi / 4)
                    vx = math.cos(angle) * 8
                    vy = math.sin(angle) * 8
                    proj = BossProjectile(self.rect.centerx, self.rect.centery, is_fire, vx, vy)
                    level.enemy_projectiles.add(proj)

class FlyingEnemy(pygame.sprite.Sprite):
    def __init__(self, x, y, theme="planet"):
        super().__init__()
        self.image = Assets.get_flying_enemy_image(theme)
        self.rect = self.image.get_rect(center=(x, y))
        self.vel_x = -2
        self.original_y = y
        self.timer = 0
        self.frozen_timer = 0

    def update(self, tiles):
        if self.frozen_timer > 0:
            self.frozen_timer -= 1
            return
            
        # Move X
        self.rect.x += self.vel_x
        for tile in tiles:
            if tile.rect.colliderect(self.rect):
                if self.vel_x > 0:
                    self.rect.right = tile.rect.left
                elif self.vel_x < 0:
                    self.rect.left = tile.rect.right
                self.vel_x *= -1 
                break

        # Move Y
        self.timer += 0.05
        import math
        self.rect.y = self.original_y + math.sin(self.timer) * 40
        
        for tile in tiles:
            if tile.rect.colliderect(self.rect):
                # Clamp Y so it doesn't glitch through vertically
                if self.rect.centery < tile.rect.centery:
                    self.rect.bottom = tile.rect.top
                else:
                    self.rect.top = tile.rect.bottom
                break

class BossProjectile(pygame.sprite.Sprite):
    def __init__(self, x, y, is_fire, vx, vy):
        super().__init__()
        self.is_fire = is_fire
        
        size = int(TILE_SIZE * 0.75)
        self.image = pygame.Surface((size, size), pygame.SRCALPHA)
        color = (255, 100, 0) if is_fire else (100, 200, 255)
        pygame.draw.circle(self.image, color, (size//2, size//2), size//2)
        pygame.draw.circle(self.image, (255, 255, 255), (size//2, size//2), size//4)
        
        self.rect = self.image.get_rect(center=(x, y))
        self.vel_x = vx
        self.vel_y = vy
        
    def update(self, tiles):
        self.rect.x += self.vel_x
        self.rect.y += self.vel_y
        for tile in tiles:
            if tile.rect.colliderect(self.rect):
                self.kill()
                break
