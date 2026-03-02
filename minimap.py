import pygame
from constants import *

class Minimap:
    def __init__(self, level, player):
        self.level = level
        self.player = player
        self.size = 250
        self.padding = 20
        self.x = SCREEN_WIDTH - self.size - self.padding
        self.y = SCREEN_HEIGHT - self.size - self.padding
        self.tile_size = self.size // max(level.width, level.height)
        
    def draw(self, screen):
        """Draw minimap in bottom right corner"""
        # Background
        bg_surface = pygame.Surface((self.size + 10, self.size + 10), pygame.SRCALPHA)
        pygame.draw.rect(bg_surface, (0, 0, 0, 180), bg_surface.get_rect(), border_radius=10)
        screen.blit(bg_surface, (self.x - 5, self.y - 5))
        
        # Draw level elements
        for x in range(self.level.width):
            for y in range(self.level.height):
                px = self.x + x * self.tile_size
                py = self.y + y * self.tile_size
                
                # Check if this tile is a wall
                if (x, y) in self.level.walls:
                    pygame.draw.rect(screen, (96, 125, 139), 
                                   (px, py, self.tile_size, self.tile_size))
        
        # Draw cold vents (blue)
        for vent in self.level.cold_vents:
            px = self.x + vent[0] * self.tile_size
            py = self.y + vent[1] * self.tile_size
            pygame.draw.rect(screen, (0, 188, 212), 
                           (px, py, self.tile_size, self.tile_size))
        
        # Draw heat sources (red)
        for heat in self.level.heat_sources:
            px = self.x + heat[0] * self.tile_size
            py = self.y + heat[1] * self.tile_size
            pygame.draw.rect(screen, (255, 87, 34), 
                           (px, py, self.tile_size, self.tile_size))
        
        # Draw collectible snowmen (yellow)
        for i, snowman in enumerate(self.level.collectible_snowmen):
            if i not in self.level.collected_snowmen:
                px = self.x + snowman[0] * self.tile_size
                py = self.y + snowman[1] * self.tile_size
                pygame.draw.circle(screen, (255, 255, 100), 
                                 (px + self.tile_size//2, py + self.tile_size//2), 
                                 max(2, self.tile_size//2))
        
        # Draw exit (green)
        ex = self.level.exit_pos[0]
        ey = self.level.exit_pos[1]
        px = self.x + ex * self.tile_size
        py = self.y + ey * self.tile_size
        pygame.draw.rect(screen, (76, 175, 80), 
                       (px, py, self.tile_size, self.tile_size))
        
        # Draw enemies (red dots)
        for enemy in self.level.enemies:
            grid_x = int(enemy.x / TILE_SIZE)
            grid_y = int(enemy.y / TILE_SIZE)
            px = self.x + grid_x * self.tile_size
            py = self.y + grid_y * self.tile_size
            pygame.draw.circle(screen, (255, 50, 50), 
                             (px + self.tile_size//2, py + self.tile_size//2), 
                             max(3, self.tile_size//2))
        
        # Draw player (bright cyan)
        player_grid_x = int(self.player.x / TILE_SIZE)
        player_grid_y = int(self.player.y / TILE_SIZE)
        px = self.x + player_grid_x * self.tile_size
        py = self.y + player_grid_y * self.tile_size
        pygame.draw.circle(screen, (0, 255, 255), 
                         (px + self.tile_size//2, py + self.tile_size//2), 
                         max(4, self.tile_size//2 + 1))
        pygame.draw.circle(screen, (255, 255, 255), 
                         (px + self.tile_size//2, py + self.tile_size//2), 
                         max(2, self.tile_size//3))
        
        # Border
        pygame.draw.rect(screen, (100, 150, 200), 
                       (self.x, self.y, self.size, self.size), 3)
        
        # Label
        font = pygame.font.Font(None, 24)
        label = font.render("MAP", True, (255, 255, 255))
        screen.blit(label, (self.x + 5, self.y - 28))