import pygame
import math
from constants import *

class Level:
    def __init__(self, level_data):
        self.name = level_data["name"]
        self.tutorial = level_data["tutorial"]
        self.width = level_data["width"]
        self.height = level_data["height"]
        self.player_start = level_data["player_start"]
        self.exit_pos = level_data["exit_pos"]
        self.walls = level_data["walls"]
        self.cold_vents = level_data.get("cold_vents", [])
        self.heat_sources = level_data.get("heat_sources", [])
        self.snowmen = level_data.get("snowmen", [])
        self.enemies = level_data.get("enemies", [])
        self.collectible_snowmen = level_data.get("collectible_snowmen", [])
        self.total_snowmen = len(self.collectible_snowmen)
        self.collected_snowmen = []
    
    def draw(self, screen):
        """Draw the level"""
        # Draw grid background
        for x in range(self.width):
            for y in range(self.height):
                pygame.draw.rect(screen, FLOOR_COLOR, 
                               (x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE))
                pygame.draw.rect(screen, (200, 200, 200), 
                               (x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE), 1)
        
        # Draw walls
        for wall in self.walls:
            x, y = wall
            pygame.draw.rect(screen, WALL_COLOR, 
                           (x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE))
        
        # Draw cold vents (with glow)
        for vent in self.cold_vents:
            x, y = vent
            pygame.draw.rect(screen, COLD_VENT, 
                           (x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE))
            glow_surface = pygame.Surface((90, 90), pygame.SRCALPHA)
            pygame.draw.circle(glow_surface, (*COLD_VENT, 50), (45, 45), 45)
            screen.blit(glow_surface, 
                       (x * TILE_SIZE + TILE_SIZE//2 - 45, 
                        y * TILE_SIZE + TILE_SIZE//2 - 45))
        
        # Draw heat sources
        for heat in self.heat_sources:
            x, y = heat
            pygame.draw.rect(screen, HEAT_SOURCE, 
                           (x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE))
            glow_surface = pygame.Surface((180, 180), pygame.SRCALPHA)
            pygame.draw.circle(glow_surface, (*HEAT_SOURCE, 40), (90, 90), 90)
            screen.blit(glow_surface, 
                       (x * TILE_SIZE + TILE_SIZE//2 - 90, 
                        y * TILE_SIZE + TILE_SIZE//2 - 90))
        
        # Draw decorative snowmen (non-collectible)
        for snowman in self.snowmen:
            x, y = snowman
            px = x * TILE_SIZE + TILE_SIZE // 2
            py = y * TILE_SIZE + TILE_SIZE // 2
            pygame.draw.circle(screen, (255, 255, 255), (px, py + 8), 18)
            pygame.draw.circle(screen, (0, 0, 0), (px, py + 8), 18, 1)
            pygame.draw.circle(screen, (255, 255, 255), (px, py - 9), 14)
            pygame.draw.circle(screen, (0, 0, 0), (px, py - 9), 14, 1)
            pygame.draw.rect(screen, (51, 51, 51), (px - 12, py - 23, 24, 4))
            pygame.draw.rect(screen, (51, 51, 51), (px - 9, py - 33, 18, 10))
            pygame.draw.rect(screen, (0, 0, 0), (px - 5, py - 12, 3, 3))
            pygame.draw.rect(screen, (0, 0, 0), (px + 2, py - 12, 3, 3))
        
        # Draw collectible snowmen with glow
        import time
        for i, snowman in enumerate(self.collectible_snowmen):
            if i not in self.collected_snowmen:
                x, y = snowman
                px = x * TILE_SIZE + TILE_SIZE // 2
                py = y * TILE_SIZE + TILE_SIZE // 2
                
                # Pulsing glow effect
                pulse = abs(math.sin(time.time() * 3)) * 0.3 + 0.7
                glow_surface = pygame.Surface((120, 120), pygame.SRCALPHA)
                glow_color = (255, 255, 100, int(80 * pulse))
                pygame.draw.circle(glow_surface, glow_color, (60, 60), 45)
                screen.blit(glow_surface, (px - 60, py - 60))
                
                # Draw collectible snowman (slightly bigger and glowing)
                pygame.draw.circle(screen, (255, 255, 255), (px, py + 12), 24)
                pygame.draw.circle(screen, (255, 255, 100), (px, py + 12), 24, 3)
                pygame.draw.circle(screen, (255, 255, 255), (px, py - 12), 18)
                pygame.draw.circle(screen, (255, 255, 100), (px, py - 12), 18, 3)
                
                # Hat
                pygame.draw.rect(screen, (51, 51, 51), (px - 15, py - 30, 30, 5))
                pygame.draw.rect(screen, (51, 51, 51), (px - 12, py - 42, 24, 12))
                
                # Eyes
                pygame.draw.rect(screen, (0, 0, 0), (px - 6, py - 15, 4, 4))
                pygame.draw.rect(screen, (0, 0, 0), (px + 2, py - 15, 4, 4))
                
                # Floating star above
                star_y = py - 55 + math.sin(time.time() * 4) * 5
                self.draw_star(screen, px, int(star_y), 12, (255, 255, 100))
        
        # Draw exit
        ex, ey = self.exit_pos
        pygame.draw.rect(screen, EXIT_COLOR, 
                       (ex * TILE_SIZE, ey * TILE_SIZE, TILE_SIZE, TILE_SIZE))
        font = pygame.font.Font(None, 32)
        text = font.render("EXIT", True, (255, 255, 255))
        text_rect = text.get_rect(center=(ex * TILE_SIZE + TILE_SIZE//2, 
                                          ey * TILE_SIZE + TILE_SIZE//2))
        screen.blit(text, text_rect)
    
    def draw_star(self, screen, x, y, size, color):
        """Draw a star shape"""
        points = []
        for i in range(5):
            angle = math.pi * 2 * i / 5 - math.pi / 2
            px = x + math.cos(angle) * size
            py = y + math.sin(angle) * size
            points.append((px, py))
            
            angle = math.pi * 2 * (i + 0.5) / 5 - math.pi / 2
            px = x + math.cos(angle) * size * 0.4
            py = y + math.sin(angle) * size * 0.4
            points.append((px, py))
        
        pygame.draw.polygon(screen, color, points)
        pygame.draw.polygon(screen, (0, 0, 0), points, 2)


LEVELS = [
    {
        "name": "The Freezer Lab",
        "tutorial": "Collect all glowing snowmen! Use WASD to move.",
        "width": 25,
        "height": 20,
        "player_start": (2, 18),
        "exit_pos": (22, 2),
        "walls": [
            *[(i, 0) for i in range(25)],
            *[(i, 19) for i in range(25)],
            *[(0, i) for i in range(20)],
            *[(24, i) for i in range(20)],
            (5, 5), (6, 5), (7, 5),
            (15, 10), (16, 10), (17, 10),
            (10, 15), (11, 15)
        ],
        "cold_vents": [(2, 2), (22, 18), (12, 10)],
        "heat_sources": [(10, 8)],
        "snowmen": [(8, 8), (18, 12)],
        "collectible_snowmen": [(5, 10), (15, 5), (20, 15)],
        "enemies": [
            {"x": 400, "y": 300, "patrol": [(400, 300), (600, 300), (600, 400), (400, 400)], "speed": 1.5, "type": "patrol"}
        ]
    },
    {
        "name": "Observation Hallway",
        "tutorial": "Collect snowmen while avoiding patrols!",
        "width": 30,
        "height": 15,
        "player_start": (2, 7),
        "exit_pos": (28, 7),
        "walls": [
            *[(i, 0) for i in range(30)],
            *[(i, 14) for i in range(30)],
            *[(0, i) for i in range(15)],
            *[(29, i) for i in range(15)],
            (8, 5), (8, 6), (8, 7), (8, 8), (8, 9),
            (20, 5), (20, 6), (20, 7), (20, 8), (20, 9)
        ],
        "cold_vents": [(5, 7), (15, 7), (25, 7)],
        "heat_sources": [(12, 3), (18, 11)],
        "snowmen": [],
        "collectible_snowmen": [(4, 4), (12, 7), (24, 10)],
        "enemies": [
            {"x": 480, "y": 336, "patrol": [(480, 336), (480, 576)], "speed": 1.8, "type": "patrol"},
            {"x": 960, "y": 576, "patrol": [(960, 576), (960, 336)], "speed": 1.8, "type": "patrol"}
        ]
    },
    {
        "name": "Storage Warehouse",
        "tutorial": "Find all 5 hidden snowmen!",
        "width": 28,
        "height": 22,
        "player_start": (2, 20),
        "exit_pos": (26, 2),
        "walls": [
            *[(i, 0) for i in range(28)],
            *[(i, 21) for i in range(28)],
            *[(0, i) for i in range(22)],
            *[(27, i) for i in range(22)],
            (5, 5), (6, 5), (5, 6), (6, 6),
            (20, 5), (21, 5), (20, 6), (21, 6),
            (12, 15), (13, 15), (12, 16), (13, 16)
        ],
        "cold_vents": [(14, 11), (3, 3), (24, 18)],
        "heat_sources": [(8, 10), (19, 10)],
        "snowmen": [(7, 8), (10, 12), (16, 9), (22, 14), (4, 16)],
        "collectible_snowmen": [(3, 8), (12, 5), (24, 12), (8, 18), (20, 18)],
        "enemies": [
            {"x": 600, "y": 450, "patrol": [(300, 450), (900, 450), (900, 600), (300, 600)], "speed": 1.2, "type": "patrol"},
            {"x": 600, "y": 675, "patrol": [(600, 300), (600, 750)], "speed": 1.2, "type": "patrol"}
        ]
    },
    {
        "name": "Ventilation Shafts",
        "tutorial": "Navigate tight spaces and collect snowmen!",
        "width": 35,
        "height": 20,
        "player_start": (2, 18),
        "exit_pos": (32, 2),
        "walls": [
            *[(i, 0) for i in range(35)],
            *[(i, 19) for i in range(35)],
            *[(0, i) for i in range(20)],
            *[(34, i) for i in range(20)],
            *[(10, i) for i in range(3, 18)],
            *[(24, i) for i in range(2, 17)]
        ],
        "cold_vents": [(5, 10), (17, 10), (30, 10)],
        "heat_sources": [(15, 5), (20, 15)],
        "snowmen": [(6, 6)],
        "collectible_snowmen": [(5, 5), (18, 5), (30, 5), (18, 15)],
        "enemies": [
            {"x": 720, "y": 480, "patrol": [(300, 480), (1050, 480)], "speed": 2.25, "type": "patrol"},
            {"x": 480, "y": 300, "patrol": [(480, 300)], "speed": 0, "type": "searcher"}
        ],
        "heat_bots": [
            {"x": 600, "y": 600, "patrol": [(600, 600), (900, 600), (900, 300), (600, 300)]}
        ]
    },
    {
        "name": "Rooftop Escape",
        "tutorial": "Collect snowmen across the rooftop!",
        "width": 30,
        "height": 25,
        "player_start": (2, 22),
        "exit_pos": (28, 2),
        "walls": [
            *[(i, 0) for i in range(30)],
            *[(i, 24) for i in range(30)],
            *[(0, i) for i in range(25)],
            *[(29, i) for i in range(25)],
            *[(i, 8) for i in range(5, 15)],
            *[(i, 8) for i in range(16, 25)],
            *[(i, 16) for i in range(5, 15)],
            *[(i, 16) for i in range(16, 25)],
            (15, 8), (15, 9), (15, 10), (15, 11), (15, 12)
        ],
        "cold_vents": [(10, 12), (20, 12), (5, 5), (25, 20)],
        "heat_sources": [(15, 4), (15, 20)],
        "snowmen": [(8, 10), (12, 10), (18, 10), (22, 10), (8, 18), (22, 18)],
        "collectible_snowmen": [(6, 6), (24, 6), (15, 12), (6, 20), (24, 20)],
        "enemies": [
            {"x": 480, "y": 450, "patrol": [(480, 450), (960, 450)], "speed": 1.95, "type": "patrol"},
            {"x": 480, "y": 675, "patrol": [(480, 675), (960, 675)], "speed": 1.95, "type": "patrol"},
            {"x": 720, "y": 225, "patrol": [(720, 225)], "speed": 0, "type": "searcher"}
        ],
        "heat_bots": [
            {"x": 720, "y": 825, "patrol": [(300, 825), (1140, 825)]}
        ]
    },
    {
        "name": "Final Dash",
        "tutorial": "Final challenge - collect all 6 snowmen!",
        "width": 40,
        "height": 20,
        "player_start": (2, 18),
        "exit_pos": (38, 2),
        "walls": [
            *[(i, 0) for i in range(40)],
            *[(i, 19) for i in range(40)],
            *[(0, i) for i in range(20)],
            *[(39, i) for i in range(20)],
            *[(12, i) for i in range(5, 15)],
            *[(24, i) for i in range(5, 15)],
            *[(i, 10) for i in range(12, 24)]
        ],
        "cold_vents": [(6, 10), (18, 10), (30, 10)],
        "heat_sources": [(12, 4), (24, 4), (18, 15)],
        "snowmen": [(10, 8), (14, 8), (20, 12), (26, 12)],
        "collectible_snowmen": [(5, 5), (35, 5), (8, 15), (30, 15), (18, 7), (18, 13)],
        "enemies": [
            {"x": 600, "y": 450, "patrol": [(600, 450), (1050, 450), (1050, 600), (600, 600)], "speed": 2.7, "type": "patrol"},
            {"x": 900, "y": 375, "patrol": [(450, 375), (1350, 375)], "speed": 3.0, "type": "patrol"},
            {"x": 1200, "y": 600, "patrol": [(1200, 300), (1200, 750)], "speed": 2.25, "type": "patrol"}
        ],
        "heat_bots": [
            {"x": 900, "y": 675, "patrol": [(450, 675), (1350, 675), (1350, 375), (450, 375)]}
        ]
    }
]