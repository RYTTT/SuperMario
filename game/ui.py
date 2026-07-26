import pygame
from .settings import *

class UI:
    def __init__(self, surface):
        self.surface = surface
        # Use default font if none available
        self.font = pygame.font.SysFont(None, 36)
        self.title_font = pygame.font.SysFont(None, 72)
        self.pause_button_rect = pygame.Rect(SCREEN_WIDTH - 60, 20, 40, 40)
        
    def draw_hud(self, score, lives, level_text):
        score_surf = self.font.render(f"Crystals: {score}", True, TEXT_COLOR)
        lives_surf = self.font.render(f"Lives: {lives}", True, TEXT_COLOR)
        level_surf = self.font.render(level_text, True, TEXT_COLOR)
        
        self.surface.blit(score_surf, (20, 20))
        self.surface.blit(lives_surf, (20, 60))
        self.surface.blit(level_surf, (SCREEN_WIDTH - 200, 20))
        
        # Draw Pause Button
        pygame.draw.rect(self.surface, (200, 200, 200), self.pause_button_rect, border_radius=5)
        pygame.draw.rect(self.surface, (50, 50, 50), (self.pause_button_rect.x + 10, self.pause_button_rect.y + 10, 8, 20))
        pygame.draw.rect(self.surface, (50, 50, 50), (self.pause_button_rect.x + 22, self.pause_button_rect.y + 10, 8, 20))

    def draw_screen(self, title, subtitle):
        self.surface.fill(BG_COLOR)
        title_surf = self.title_font.render(title, True, TEXT_COLOR)
        subtitle_surf = self.font.render(subtitle, True, TEXT_COLOR)
        
        title_rect = title_surf.get_rect(center=(SCREEN_WIDTH/2, SCREEN_HEIGHT/2 - 50))
        subtitle_rect = subtitle_surf.get_rect(center=(SCREEN_WIDTH/2, SCREEN_HEIGHT/2 + 20))
        
        self.surface.blit(title_surf, title_rect)
        self.surface.blit(subtitle_surf, subtitle_rect)

