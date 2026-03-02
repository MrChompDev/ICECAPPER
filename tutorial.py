import pygame
from constants import *

class TutorialManager:
    def __init__(self):
        self.tutorials = {
            'movement': {
                'title': 'Movement',
                'text': 'Use ARROW KEYS or WASD to move around',
                'shown': False,
                'priority': 1
            },
            'forms': {
                'title': 'Shape-Shifting',
                'text': 'Press 1-4 to change forms: 1=Cube 2=Snowman 3=Icicle 4=Puddle',
                'shown': False,
                'priority': 2
            },
            'temperature': {
                'title': 'Temperature',
                'text': 'Stay near BLUE vents to keep cold. Avoid RED heat sources!',
                'shown': False,
                'priority': 3
            },
            'snowmen': {
                'title': 'Collectibles',
                'text': 'Collect all SNOWMEN before reaching the GREEN exit',
                'shown': False,
                'priority': 4
            },
            'enemies': {
                'title': 'Enemies',
                'text': 'Avoid RED scientists! They will catch you!',
                'shown': False,
                'priority': 5
            },
            'minimap': {
                'title': 'Minimap',
                'text': 'Press M to toggle the minimap on/off',
                'shown': False,
                'priority': 6
            },
            'pause': {
                'title': 'Pause',
                'text': 'Press ESC to pause the game',
                'shown': False,
                'priority': 7
            }
        }
        self.current_tutorial = None
        self.tutorial_timer = 0
        self.tutorial_duration = 300  # 5 seconds at 60 FPS
        self.tutorial_queue = []
        
    def show_tutorial(self, tutorial_id):
        """Queue a tutorial to be shown"""
        if tutorial_id in self.tutorials and not self.tutorials[tutorial_id]['shown']:
            self.tutorials[tutorial_id]['shown'] = True
            self.tutorial_queue.append(tutorial_id)
    
    def update(self):
        """Update tutorial display"""
        if self.current_tutorial:
            self.tutorial_timer -= 1
            if self.tutorial_timer <= 0:
                self.current_tutorial = None
        
        # Show next tutorial in queue
        if not self.current_tutorial and len(self.tutorial_queue) > 0:
            tutorial_id = self.tutorial_queue.pop(0)
            self.current_tutorial = self.tutorials[tutorial_id]
            self.tutorial_timer = self.tutorial_duration
    
    def draw(self, screen):
        """Draw current tutorial"""
        if not self.current_tutorial:
            return
        
        # Calculate alpha for fade effect
        if self.tutorial_timer < 30:
            alpha = int(self.tutorial_timer * 8.5)
        elif self.tutorial_timer > self.tutorial_duration - 30:
            alpha = int((self.tutorial_duration - self.tutorial_timer) * 8.5)
        else:
            alpha = 255
        
        # Tutorial box dimensions
        box_width = 700
        box_height = 140
        box_x = SCREEN_WIDTH // 2 - box_width // 2
        box_y = SCREEN_HEIGHT - 200
        
        # Background
        bg_surface = pygame.Surface((box_width, box_height), pygame.SRCALPHA)
        pygame.draw.rect(bg_surface, (20, 30, 50, int(alpha * 0.95)), bg_surface.get_rect(), border_radius=20)
        pygame.draw.rect(bg_surface, (100, 200, 255, alpha), bg_surface.get_rect(), 4, border_radius=20)
        screen.blit(bg_surface, (box_x, box_y))
        
        # Icon
        icon_font = pygame.font.Font(None, 60)
        icon = icon_font.render("💡", True, (255, 255, 100))
        icon.set_alpha(alpha)
        screen.blit(icon, (box_x + 20, box_y + 15))
        
        # Title
        title_font = pygame.font.Font(None, 48)
        title_surface = title_font.render(self.current_tutorial['title'], True, (100, 200, 255))
        title_surface.set_alpha(alpha)
        screen.blit(title_surface, (box_x + 90, box_y + 20))
        
        # Text
        text_font = pygame.font.Font(None, 32)
        text_surface = text_font.render(self.current_tutorial['text'], True, (255, 255, 255))
        text_surface.set_alpha(alpha)
        screen.blit(text_surface, (box_x + 90, box_y + 70))
        
        # Progress bar
        progress = self.tutorial_timer / self.tutorial_duration
        bar_width = box_width - 40
        bar_height = 4
        bar_x = box_x + 20
        bar_y = box_y + box_height - 15
        
        pygame.draw.rect(screen, (50, 50, 50, alpha), (bar_x, bar_y, bar_width, bar_height), border_radius=2)
        pygame.draw.rect(screen, (100, 200, 255, alpha), (bar_x, bar_y, int(bar_width * progress), bar_height), border_radius=2)
    
    def reset(self):
        """Reset all tutorials"""
        for tutorial in self.tutorials.values():
            tutorial['shown'] = False
        self.current_tutorial = None
        self.tutorial_timer = 0
        self.tutorial_queue.clear()
    
    def skip_current(self):
        """Skip the current tutorial"""
        self.current_tutorial = None
        self.tutorial_timer = 0