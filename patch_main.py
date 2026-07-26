import re

with open("main.py", "r") as f:
    code = f.read()

# 1. load_level state handling
code = code.replace(
    "if carry_over_state and self.level and self.level.player:\n            prev_state = self.level.player.state",
    "if carry_over_state and self.level and len(self.level.players) > 0:\n            prev_state = self.level.players[0].state"
)
code = code.replace(
    "self.level.player.set_state(prev_state)",
    "for p in self.level.players:\n            p.set_state(prev_state)"
)

# 2. handle_damage
code = code.replace(
    """    def handle_damage(self):
        if self.level.player.invincible_timer == 0:
            if self.current_level_idx == 5 and self.boss_hp > 1:
                self.boss_hp -= 1
                self.level.player.invincible_timer = 60
            elif self.level.player.state == "Big":
                self.level.player.shrink()
            else:
                self.lives -= 1
                if self.lives > 0:
                    self.load_level()
                else:
                    self.state = "GAME_OVER\"\"\"",
    """    def handle_damage(self, player):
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
                    else:
                        self.state = "GAME_OVER\"\"\""
)

# 3. Input removal
code = code.replace(
    """                elif self.state == "PLAYING":
                    if event.key == pygame.K_SPACE:
                        self.level.player.jump()
                    elif event.key == pygame.K_f:
                        self.level.player.flip_gravity()
                    elif event.key == pygame.K_p or event.key == pygame.K_ESCAPE:
                        self.state = "PAUSED\"\"\"",
    """                elif self.state == "PLAYING":
                    if event.key == pygame.K_p or event.key == pygame.K_ESCAPE:
                        self.state = "PAUSED\"\"\""
)

# 4. Warp inputs
warp_old = """                    elif event.key == pygame.K_DOWN:
                        player = self.level.player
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
                                    break"""
warp_new = """                    elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                        for player in self.level.players:
                            if player.dead: continue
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
                                        break"""
code = code.replace(warp_old, warp_new)

with open("main.py", "w") as f:
    f.write(code)
