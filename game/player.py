import pygame
from .settings import *
from .assets import Assets

class Player(pygame.sprite.Sprite):
    def __init__(self, x, y, input_scheme="WASD", player_id=1):
        super().__init__()
        self.input_scheme = input_scheme
        self.player_id = player_id
        self.prev_keys = pygame.key.get_pressed()
        self.base_image_normal = Assets.get_player_image(False, "Small", False, self.player_id)
        self.base_image_flipped = Assets.get_player_image(True, "Small", False, self.player_id)
        self.base_jump_normal = Assets.get_player_image(False, "Small", True, self.player_id)
        self.base_jump_flipped = Assets.get_player_image(True, "Small", True, self.player_id)
        self.image_normal = self.base_image_normal
        self.image_flipped = self.base_image_flipped
        self.image_jump_normal = self.base_jump_normal
        self.image_jump_flipped = self.base_jump_flipped
        self.image = self.image_normal
        self.rect = self.image.get_rect(topleft=(x, y))
        
        self.vel_x = 0
        self.vel_y = 0
        
        self.is_flipped = False
        self.on_ground = False
        self.coyote_timer = 0
        self.jump_buffer_timer = 0

        self.dead = False
        self.won = False
        self.state = "Small" # Can be Small, Big, Fire, Ice
        self.invincible_timer = 0
        self.shoot_cooldown = 0
        self.frozen_timer = 0
        self.facing_right = True

    def get_input(self):
        keys = pygame.key.get_pressed()
        
        # Determine keys based on scheme
        if self.input_scheme == "WASD":
            key_left = keys[pygame.K_a]
            key_right = keys[pygame.K_d]
            key_jump = keys[pygame.K_w]
            key_flip = keys[pygame.K_s]
            
            prev_jump = self.prev_keys[pygame.K_w]
            prev_flip = self.prev_keys[pygame.K_s]
            
        else:
            key_left = keys[pygame.K_LEFT]
            key_right = keys[pygame.K_RIGHT]
            key_jump = keys[pygame.K_UP]
            key_flip = keys[pygame.K_DOWN]
            
            prev_jump = self.prev_keys[pygame.K_UP]
            prev_flip = self.prev_keys[pygame.K_DOWN]
        

        # Jump & Flip triggers (on key down)
        if key_jump and not prev_jump:
            self.jump()
        if key_flip and not prev_flip:
            self.flip_gravity()
            
        self.prev_keys = keys
        
        # Sprinting
        is_sprinting = keys[pygame.K_LSHIFT] if self.input_scheme == "WASD" else (keys[pygame.K_RCTRL] or keys[pygame.K_RSHIFT])
        accel = ACCEL_RUN if is_sprinting else ACCEL_WALK
        max_speed = MAX_SPEED_RUN if is_sprinting else MAX_SPEED_WALK
        
        # Horizontal movement
        if key_left:
            self.vel_x -= accel
            self.facing_right = False
        elif key_right:
            self.vel_x += accel
            self.facing_right = True
        else:
            if self.on_ground:
                self.vel_x *= FRICTION
            else:
                self.vel_x *= AIR_FRICTION
                
        if self.vel_x > max_speed:
            self.vel_x = max_speed
        elif self.vel_x < -max_speed:
            self.vel_x = -max_speed
            
        if abs(self.vel_x) < 0.1:
            self.vel_x = 0

    def jump(self):
        self.jump_buffer_timer = JUMP_BUFFER

    def flip_gravity(self):
        self.is_flipped = not self.is_flipped
        self.image = self.image_flipped if self.is_flipped else self.image_normal

    def set_state(self, new_state):
        if self.state == new_state and new_state in ("Fire", "Ice", "Big", "Star", "AntiGrav"):
            return
            
        old_state = self.state
        self.state = new_state
        if new_state == "Star":
            self.invincible_timer = 999999
        
        # Load new base images
        base_normal = Assets.get_player_image(False, self.state, False, self.player_id)
        base_flipped = Assets.get_player_image(True, self.state, False, self.player_id)
        base_jump_normal = Assets.get_player_image(False, self.state, True, self.player_id)
        base_jump_flipped = Assets.get_player_image(True, self.state, True, self.player_id)
        
        bottom = self.rect.bottom
        centerx = self.rect.centerx
        
        if self.state == "Small":
            self.image_normal = base_normal
            self.image_flipped = base_flipped
            self.image_jump_normal = base_jump_normal
            self.image_jump_flipped = base_jump_flipped
        else:
            self.image_normal = pygame.transform.scale(base_normal, (TILE_SIZE - 4, int(TILE_SIZE * 1.8)))
            self.image_flipped = pygame.transform.scale(base_flipped, (TILE_SIZE - 4, int(TILE_SIZE * 1.8)))
            self.image_jump_normal = pygame.transform.scale(base_jump_normal, (TILE_SIZE - 4, int(TILE_SIZE * 1.8)))
            self.image_jump_flipped = pygame.transform.scale(base_jump_flipped, (TILE_SIZE - 4, int(TILE_SIZE * 1.8)))
            
        self.image = self.image_flipped if self.is_flipped else self.image_normal
        self.rect = self.image.get_rect(midbottom=(centerx, bottom))
        if self.is_flipped:
            self.rect.top = bottom - self.rect.height

    def grow(self):
        if self.state == "Small":
            self.set_state("Big")

    def shrink(self):
        if self.state != "Small":
            # If Fire or Ice, downgrade to Big. If Big, downgrade to Small.
            if self.state in ("Fire", "Ice"):
                self.set_state("Big")
            else:
                self.set_state("Small")
            self.invincible_timer = 60

    def apply_gravity(self):
        if self.state == "AntiGrav":
            keys = pygame.key.get_pressed()
            up_pressed = keys[pygame.K_w] if self.input_scheme == "WASD" else keys[pygame.K_UP]
            down_pressed = keys[pygame.K_s] if self.input_scheme == "WASD" else keys[pygame.K_DOWN]
            
            if up_pressed:
                self.vel_y -= 0.5
            elif down_pressed:
                self.vel_y += 0.5
            else:
                self.vel_y *= 0.9 # Friction
            
            if self.vel_y > 8: self.vel_y = 8
            elif self.vel_y < -8: self.vel_y = -8
            return

        if self.is_flipped:
            self.vel_y -= GRAVITY
            if self.vel_y < -MAX_FALL_SPEED:
                self.vel_y = -MAX_FALL_SPEED
        else:
            self.vel_y += GRAVITY
            if self.vel_y > MAX_FALL_SPEED:
                self.vel_y = MAX_FALL_SPEED

    def update(self, tiles, level=None):
        if self.frozen_timer > 0:
            self.frozen_timer -= 1
            # Apply gravity so player falls while frozen
            self.apply_gravity()
            self.vel_x = 0
            
            # X collision
            self.rect.x += self.vel_x
            for tile in tiles:
                if tile.rect.colliderect(self.rect):
                    if self.vel_x > 0:
                        self.rect.right = tile.rect.left
                    elif self.vel_x < 0:
                        self.rect.left = tile.rect.right
                    self.vel_x = 0
            
            # Y collision
            self.rect.y += self.vel_y
            for tile in tiles:
                if tile.rect.colliderect(self.rect):
                    if self.vel_y > 0:
                        self.rect.bottom = tile.rect.top
                        self.on_ground = True
                    elif self.vel_y < 0:
                        self.rect.top = tile.rect.bottom
                    self.vel_y = 0
            return
            
        if self.invincible_timer > 0:
            self.invincible_timer -= 1
            
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1
            
        self.get_input()
        
        keys = pygame.key.get_pressed()
        key_shoot = keys[pygame.K_LSHIFT] if self.input_scheme == "WASD" else keys[pygame.K_RSHIFT]
        if key_shoot and self.shoot_cooldown == 0 and self.state in ("Fire", "Ice") and level:
            self.shoot_cooldown = 15
            level.spawn_projectile(self)
        self.apply_gravity()

        # Handle jump buffer and coyote time
        if self.jump_buffer_timer > 0:
            if self.is_flipped:
                self.vel_y = -JUMP_SPEED # Downward jump towards the top
            else:
                self.vel_y = JUMP_SPEED # Upward jump towards the bottom
            self.jump_buffer_timer = 0
            self.coyote_timer = 0
        
        if self.jump_buffer_timer > 0:
            self.jump_buffer_timer -= 1
            
        if self.on_ground:
            self.coyote_timer = COYOTE_TIME
        elif self.coyote_timer > 0:
            self.coyote_timer -= 1

        self.on_ground = False

        # X collision
        self.rect.x += self.vel_x
        for tile in tiles:
            if tile.rect.colliderect(self.rect):
                if self.vel_x > 0:
                    self.rect.right = tile.rect.left
                elif self.vel_x < 0:
                    self.rect.left = tile.rect.right

        # Y collision
        self.rect.y += self.vel_y
        for tile in tiles:
            if tile.rect.colliderect(self.rect):
                if self.vel_y > 0:
                    self.rect.bottom = tile.rect.top
                    self.vel_y = 0
                    if not self.is_flipped:
                        self.on_ground = True
                elif self.vel_y < 0:
                    self.rect.top = tile.rect.bottom
                    self.vel_y = 0
                    
                    if not self.is_flipped and level and hasattr(tile, 'bump'):
                        tile.bump(self.state)
                        
                    if self.is_flipped:
                        self.on_ground = True

        # Animation
        is_jumping_flame = False
        if not self.is_flipped and self.vel_y < 0:
            is_jumping_flame = True
        elif self.is_flipped and self.vel_y > 0:
            is_jumping_flame = True
            
        if is_jumping_flame:
            self.image = self.image_jump_flipped if self.is_flipped else self.image_jump_normal
        else:
            self.image = self.image_flipped if self.is_flipped else self.image_normal
