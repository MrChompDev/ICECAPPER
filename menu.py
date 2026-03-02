import pygame
import random
from constants import *

class MainMenu:
    def __init__(self, screen, audio):
        self.screen = screen
        self.audio = audio
        self.state = 'main'
        self.selected_option = 0
        self.options = ['Start Game', 'Settings', 'Credits', 'Quit']
        self.cutscene_frame = 0
        self.cutscene_char_index = 0
        self.cutscene_timer = 0
        self.cutscene_panels = [
            {"text": "Deep in a research facility...", "subtext": "", "duration": 120},
            {"text": "Scientists discovered a mysterious ice sample", "subtext": "with unusual properties.", "duration": 150},
            {"text": "The ice was... alive.", "subtext": "Conscious. Aware.", "duration": 150},
            {"text": "They called it 'Cube.'", "subtext": "", "duration": 120},
            {"text": "The scientists decided to melt Cube down", "subtext": "for analysis.", "duration": 150},
            {"text": "But Cube had other plans...", "subtext": "", "duration": 120},
            {"text": "Tonight, Cube escapes.", "subtext": "Destination: The Arctic.", "duration": 150}
        ]
    
    def handle_event(self, event):
        if self.state == 'main':
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_UP, pygame.K_w):
                    self.selected_option = (self.selected_option - 1) % len(self.options)
                    self.audio.play_sfx('menu_select')
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    self.selected_option = (self.selected_option + 1) % len(self.options)
                    self.audio.play_sfx('menu_select')
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    self.audio.play_sfx('menu_select')
                    return self.options[self.selected_option]
        elif self.state == 'cutscene':
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_SPACE, pygame.K_RETURN):
                    self.cutscene_frame += 1
                    self.cutscene_char_index = 0
                    self.audio.play_sfx('menu_select')
                    if self.cutscene_frame >= len(self.cutscene_panels):
                        return 'Start Game'
                elif event.key == pygame.K_ESCAPE:
                    return 'Start Game'
        elif self.state == 'credits':
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_ESCAPE, pygame.K_SPACE):
                    self.state = 'main'
                    self.audio.play_sfx('menu_select')
        return None
    
    def update(self):
        if self.state == 'cutscene':
            self.cutscene_timer += 1
            if self.cutscene_timer % 2 == 0:
                panel = self.cutscene_panels[self.cutscene_frame]
                total_chars = len(panel["text"]) + len(panel["subtext"])
                if self.cutscene_char_index < total_chars:
                    self.cutscene_char_index += 1
            if self.cutscene_timer > self.cutscene_panels[self.cutscene_frame]["duration"]:
                self.cutscene_frame += 1
                self.cutscene_char_index = 0
                self.cutscene_timer = 0
                if self.cutscene_frame >= len(self.cutscene_panels):
                    return 'Start Game'
        return None
    
    def draw(self):
        if self.state == 'main':
            self.draw_main_menu()
        elif self.state == 'cutscene':
            self.draw_cutscene()
        elif self.state == 'credits':
            self.draw_credits()
    
    def draw_main_menu(self):
        for y in range(SCREEN_HEIGHT):
            color_value = int(227 - (y / SCREEN_HEIGHT) * 50)
            pygame.draw.line(self.screen, (color_value, 242, 253), (0, y), (SCREEN_WIDTH, y))
        import time
        t = time.time()
        for i in range(40):
            x = (i * 80 + int(t * 30) % SCREEN_WIDTH) % SCREEN_WIDTH
            y = (i * 120 + int(t * 45)) % SCREEN_HEIGHT
            size = 3 + (i % 4)
            pygame.draw.circle(self.screen, (255, 255, 255), (x, y), size)
        font_title = pygame.font.Font(None, 180)
        title = font_title.render("ICECAPER", True, (100, 200, 255))
        title_shadow = font_title.render("ICECAPER", True, (50, 100, 150))
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 250))
        shadow_rect = title_rect.copy()
        shadow_rect.x += 6
        shadow_rect.y += 6
        self.screen.blit(title_shadow, shadow_rect)
        self.screen.blit(title, title_rect)
        font_sub = pygame.font.Font(None, 56)
        subtitle = font_sub.render("A Stealth Escape Adventure", True, (50, 150, 200))
        subtitle_rect = subtitle.get_rect(center=(SCREEN_WIDTH // 2, 370))
        self.screen.blit(subtitle, subtitle_rect)
        cube_x = SCREEN_WIDTH // 2
        cube_y = 500
        cube_size = 60
        bounce = int(abs(t * 3 % 2 - 1) * 15)
        cube_y -= bounce
        pygame.draw.rect(self.screen, (77, 210, 255), (cube_x - cube_size//2, cube_y - cube_size//2, cube_size, cube_size))
        pygame.draw.rect(self.screen, (255, 255, 255), (cube_x - cube_size//2 + 8, cube_y - cube_size//2 + 8, cube_size//2, cube_size//2))
        pygame.draw.rect(self.screen, (0, 0, 0), (cube_x - cube_size//2, cube_y - cube_size//2, cube_size, cube_size), 4)
        font_menu = pygame.font.Font(None, 72)
        start_y = 650
        for i, option in enumerate(self.options):
            if i == self.selected_option:
                color = (255, 255, 255)
                text = font_menu.render(f"> {option} <", True, color)
                glow = pygame.Surface((text.get_width() + 40, text.get_height() + 20), pygame.SRCALPHA)
                pygame.draw.rect(glow, (100, 200, 255, 80), glow.get_rect(), border_radius=15)
                glow_rect = glow.get_rect(center=(SCREEN_WIDTH // 2, start_y + i * 100))
                self.screen.blit(glow, glow_rect)
            else:
                color = (150, 200, 230)
                text = font_menu.render(option, True, color)
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, start_y + i * 100))
            self.screen.blit(text, text_rect)
        font_small = pygame.font.Font(None, 36)
        instructions = font_small.render("Use W/S or Arrow Keys, ENTER to select", True, (100, 150, 180))
        inst_rect = instructions.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 50))
        self.screen.blit(instructions, inst_rect)
    
    def draw_cutscene(self):
        self.screen.fill((10, 20, 30))
        if self.cutscene_frame < len(self.cutscene_panels):
            panel = self.cutscene_panels[self.cutscene_frame]
            alpha = min(255, self.cutscene_timer * 5)
            font_big = pygame.font.Font(None, 72)
            text_to_show = panel["text"][:self.cutscene_char_index]
            text = font_big.render(text_to_show, True, (200, 230, 255))
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 80))
            text_surface = pygame.Surface((text.get_width() + 20, text.get_height() + 20), pygame.SRCALPHA)
            text_with_alpha = text.copy()
            text_with_alpha.set_alpha(alpha)
            text_surface.blit(text_with_alpha, (10, 10))
            self.screen.blit(text_surface, (text_rect.x - 10, text_rect.y - 10))
            if self.cutscene_char_index > len(panel["text"]):
                font_small = pygame.font.Font(None, 54)
                subtext_chars = self.cutscene_char_index - len(panel["text"])
                subtext_to_show = panel["subtext"][:subtext_chars]
                subtext = font_small.render(subtext_to_show, True, (150, 180, 200))
                subtext_rect = subtext.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 30))
                subtext_surface = pygame.Surface((subtext.get_width() + 20, subtext.get_height() + 20), pygame.SRCALPHA)
                subtext_with_alpha = subtext.copy()
                subtext_with_alpha.set_alpha(alpha)
                subtext_surface.blit(subtext_with_alpha, (10, 10))
                self.screen.blit(subtext_surface, (subtext_rect.x - 10, subtext_rect.y - 10))
            self.draw_cutscene_illustration(self.cutscene_frame)
            font_tiny = pygame.font.Font(None, 32)
            skip = font_tiny.render("Press SPACE to continue, ESC to skip", True, (100, 130, 150))
            skip_rect = skip.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 50))
            self.screen.blit(skip, skip_rect)
            dot_y = SCREEN_HEIGHT - 100
            dot_spacing = 30
            total_width = len(self.cutscene_panels) * dot_spacing
            start_x = (SCREEN_WIDTH - total_width) // 2
            for i in range(len(self.cutscene_panels)):
                x = start_x + i * dot_spacing
                if i == self.cutscene_frame:
                    pygame.draw.circle(self.screen, (100, 200, 255), (x, dot_y), 9)
                elif i < self.cutscene_frame:
                    pygame.draw.circle(self.screen, (50, 100, 150), (x, dot_y), 6)
                else:
                    pygame.draw.circle(self.screen, (30, 50, 70), (x, dot_y), 6)
    
    def draw_cutscene_illustration(self, frame):
        cx = SCREEN_WIDTH // 2
        cy = SCREEN_HEIGHT // 2 + 250
        if frame == 0:
            pygame.draw.rect(self.screen, (40, 60, 80), (cx - 120, cy - 60, 240, 120))
            pygame.draw.rect(self.screen, (100, 120, 140), (cx - 90, cy - 45, 45, 45))
            pygame.draw.rect(self.screen, (100, 120, 140), (cx + 45, cy - 45, 45, 45))
        elif frame in (1, 2):
            pygame.draw.circle(self.screen, (50, 100, 150), (cx, cy), 75, 4)
            pygame.draw.rect(self.screen, (77, 210, 255), (cx - 30, cy - 30, 60, 60))
            pygame.draw.rect(self.screen, (255, 255, 255), (cx - 22, cy - 22, 22, 22))
        elif frame == 3:
            pygame.draw.rect(self.screen, (77, 210, 255), (cx - 45, cy - 45, 90, 90))
            pygame.draw.rect(self.screen, (255, 255, 255), (cx - 30, cy - 30, 38, 38))
            pygame.draw.circle(self.screen, (0, 100, 150), (cx - 15, cy - 8), 6)
            pygame.draw.circle(self.screen, (0, 100, 150), (cx + 15, cy - 8), 6)
        elif frame == 4:
            for i in range(3):
                pygame.draw.line(self.screen, (255, 100, 50), (cx - 60 + i * 60, cy - 90), (cx - 45 + i * 60, cy - 60), 5)
            pygame.draw.rect(self.screen, (77, 210, 255), (cx - 30, cy, 60, 60))
        elif frame == 5:
            pygame.draw.rect(self.screen, (77, 210, 255), (cx, cy - 30, 60, 60))
            for i in range(5):
                pygame.draw.line(self.screen, (100, 150, 200), (cx - 75 - i * 15, cy + i * 8), (cx - 45 - i * 15, cy + i * 8), 3)
        elif frame == 6:
            points = [(cx - 90, cy), (cx - 45, cy - 60), (cx, cy)]
            pygame.draw.polygon(self.screen, (150, 180, 200), points)
            points2 = [(cx, cy), (cx + 45, cy - 75), (cx + 90, cy)]
            pygame.draw.polygon(self.screen, (120, 150, 180), points2)
            for i in range(15):
                random.seed(i)
                sx = cx + random.randint(-120, 120)
                sy = cy + random.randint(-90, 30)
                pygame.draw.circle(self.screen, (255, 255, 255), (sx, sy), 3)
    
    def draw_credits(self):
        self.screen.fill((20, 30, 50))
        font_title = pygame.font.Font(None, 100)
        font_text = pygame.font.Font(None, 56)
        font_small = pygame.font.Font(None, 38)
        title = font_title.render("CREDITS", True, (100, 200, 255))
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 150))
        self.screen.blit(title, title_rect)
        credits_list = [
            ("Game Design", 320),
            ("Mr.Chomp", 380),
            ("Programming", 500),
            ("Python + Pygame", 560),
            ("Music & SFX", 680),
            ("Procedurally Generated", 740),
            ("Special Thanks", 860),
            ("You for playing!", 920)
        ]
        for text, y in credits_list:
            rendered = font_text.render(text, True, (200, 220, 240))
            rect = rendered.get_rect(center=(SCREEN_WIDTH // 2, y))
            self.screen.blit(rendered, rect)
        back = font_small.render("Press ESC or SPACE to return", True, (150, 170, 200))
        back_rect = back.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 70))
        self.screen.blit(back, back_rect)
    
    def start_cutscene(self):
        self.state = 'cutscene'
        self.cutscene_frame = 0
        self.cutscene_char_index = 0
        self.cutscene_timer = 0