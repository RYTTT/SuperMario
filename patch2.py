import re

with open("main.py", "r") as f:
    content = f.read()

start_marker = "    def update(self):\n"
end_marker = "    def draw_grass_background(self):\n"

start_idx = content.find(start_marker)
end_idx = content.find(end_marker)

new_update = """    def update(self):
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

"""

new_content = content[:start_idx] + new_update + content[end_idx:]

with open("main.py", "w") as f:
    f.write(new_content)
