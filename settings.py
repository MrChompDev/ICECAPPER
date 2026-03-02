import pygame
from constants import *

class SettingsMenu:
    def __init__(self, screen, audio_manager):
        self.screen = screen
        self.audio = audio_manager
        self.selected_option = 0
        self.adjusting = None
        
        self.options = [
            {'name': 'Music Volume', 'type': 'slider', 'value': self.audio.music_volume, 'key': 'music_volume'},
            {'name': 'SFX Volume', 'type': 'slider', 'value': self.audio.sfx_volume, 'key': 'sfx_volume'},
            {'name': 'Music', 'type': 'toggle', 'value': self.audio.music_enabled, 'key': 'music_enabled'},
            {'name': 'SFX', 'type': 'toggle', 'value': self.audio.sfx_enabled, 'key': 'sfx_enabled'},
            {'name': 'Back', 'type': 'button', 'value': None, 'key': 'back'}
        ]
    
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                return 'back'
            
            if event.key in (pygame.K_UP, pygame.K_w):
                self.selected_option = (self.selected_option - 1) % len(self.options)
                self.audio.play_sfx('menu_select')
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.selected_option = (self.selected_option + 1) % len(self.options)
                self.audio.play_sfx('menu_select')
            
            option = self.options[self.selected_option]
            
            if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                if option['type'] == 'button' and option['key'] == 'back':
                    return 'back'
                elif option['type'] == 'toggle':
                    self.toggle_option(option)
            
            elif event.key in (pygame.K_LEFT, pygame.K_a):
                if option['type'] == 'slider':
                    self.adjust_slider(option, -0.1)
            elif event.key in (pygame.K_RIGHT, pygame.K_d):
                if option['type'] == 'slider':
                    self.adjust_slider(option, 0.1)
        
        return None
    
    def toggle_option(self, option):
        option['value'] = not option['value']
        if option['key'] == 'music_enabled':
            self.audio.music_enabled = option['value']
            if option['value']:
                pygame.mixer.music.unpause()
            else:
                pygame.mixer.music.pause()
        elif option['key'] == 'sfx_enabled':
            self.audio.sfx_enabled = option['value']
        self.audio.play_sfx('menu_select')
    
    def adjust_slider(self, option, amount):
        option['value'] = max(0.0, min(1.0, option['value'] + amount))
        if option['key'] == 'music_volume':
            self.audio.set_music_volume(option['value'])
        elif option['key'] == 'sfx_volume':
            self.audio.set_sfx_volume(option['value'])
        self.audio.play_sfx('menu_select')
    
    def draw(self):
        # Semi-transparent overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        pygame.draw.rect(overlay, (0, 0, 0, 200), (0, 0, SCREEN_WIDTH, SCREEN_HEIGHT))
        self.screen.blit(overlay, (0, 0))
        
        # Title
        font_title = pygame.font.Font(None, 80)
        title = font_title.render("SETTINGS", True, (100, 200, 255))
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 150))
        self.screen.blit(title, title_rect)
        
        # Options
        font_option = pygame.font.Font(None, 48)
        start_y = 300
        spacing = 80
        
        for i, option in enumerate(self.options):
            y = start_y + i * spacing
            
            # Highlight selected
            if i == self.selected_option:
                highlight = pygame.Surface((600, 70), pygame.SRCALPHA)
                pygame.draw.rect(highlight, (100, 200, 255, 50), highlight.get_rect(), border_radius=10)
                self.screen.blit(highlight, (SCREEN_WIDTH // 2 - 300, y - 10))
            
            # Option name
            color = (255, 255, 255) if i == self.selected_option else (150, 180, 200)
            text = font_option.render(option['name'], True, color)
            text_rect = text.get_rect(midleft=(SCREEN_WIDTH // 2 - 250, y + 20))
            self.screen.blit(text, text_rect)
            
            # Option value
            if option['type'] == 'slider':
                self.draw_slider(SCREEN_WIDTH // 2 + 50, y + 20, option['value'])
            elif option['type'] == 'toggle':
                self.draw_toggle(SCREEN_WIDTH // 2 + 50, y + 20, option['value'])
        
        # Instructions
        font_small = pygame.font.Font(None, 28)
        instructions = [
            "W/S - Navigate",
            "A/D - Adjust sliders",
            "SPACE - Toggle",
            "ESC - Back"
        ]
        
        inst_y = SCREEN_HEIGHT - 150
        for i, inst in enumerate(instructions):
            text = font_small.render(inst, True, (150, 170, 200))
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, inst_y + i * 30))
            self.screen.blit(text, text_rect)
    
    def draw_slider(self, x, y, value):
        """Draw volume slider"""
        slider_width = 200
        slider_height = 10
        
        # Background
        pygame.draw.rect(self.screen, (50, 70, 90), 
                        (x, y - slider_height // 2, slider_width, slider_height),
                        border_radius=5)
        
        # Fill
        fill_width = int(slider_width * value)
        pygame.draw.rect(self.screen, (100, 200, 255), 
                        (x, y - slider_height // 2, fill_width, slider_height),
                        border_radius=5)
        
        # Handle
        handle_x = x + fill_width
        pygame.draw.circle(self.screen, (255, 255, 255), (handle_x, y), 12)
        pygame.draw.circle(self.screen, (100, 200, 255), (handle_x, y), 10)
        
        # Value text
        font = pygame.font.Font(None, 32)
        value_text = font.render(f"{int(value * 100)}%", True, (255, 255, 255))
        self.screen.blit(value_text, (x + slider_width + 20, y - 12))
    
    def draw_toggle(self, x, y, value):
        """Draw toggle switch"""
        toggle_width = 80
        toggle_height = 40
        
        # Background
        bg_color = (100, 200, 255) if value else (50, 70, 90)
        pygame.draw.rect(self.screen, bg_color, 
                        (x, y - toggle_height // 2, toggle_width, toggle_height),
                        border_radius=20)
        
        # Circle
        circle_x = x + toggle_width - 25 if value else x + 25
        pygame.draw.circle(self.screen, (255, 255, 255), (circle_x, y), 18)
        
        # Text
        font = pygame.font.Font(None, 32)
        text = font.render("ON" if value else "OFF", True, (255, 255, 255))
        self.screen.blit(text, (x + toggle_width + 20, y - 12))