import pygame
from constants import *

class AchievementManager:
    def __init__(self, audio):
        self.audio = audio
        self.achievements = {
            'speedrunner': {
                'name': 'Speedrunner',
                'description': 'Complete a level in under 30 seconds',
                'unlocked': False,
                'icon': '⚡'
            },
            'flawless': {
                'name': 'Flawless',
                'description': 'Complete the game without dying',
                'unlocked': False,
                'icon': '💎'
            },
            'collector': {
                'name': 'Collector',
                'description': 'Collect all snowmen in the game',
                'unlocked': False,
                'icon': '⛄'
            },
            'shapeshifter': {
                'name': 'Shapeshifter',
                'description': 'Use all 4 forms in a single level',
                'unlocked': False,
                'icon': '🔄'
            },
            'survivor': {
                'name': 'Survivor',
                'description': 'Complete a level with less than 20% temperature',
                'unlocked': False,
                'icon': '🔥'
            }
        }
        self.notifications = []
        self.notification_timer = 0
    
    def unlock(self, achievement_id):
        """Unlock an achievement"""
        if achievement_id in self.achievements and not self.achievements[achievement_id]['unlocked']:
            self.achievements[achievement_id]['unlocked'] = True
            achievement = self.achievements[achievement_id]
            self.notifications.append({
                'name': achievement['name'],
                'icon': achievement['icon'],
                'timer': 180  # Show for 3 seconds at 60 FPS
            })
            self.audio.play_sfx('level_complete')
            print(f"🏆 Achievement Unlocked: {achievement['name']}")
    
    def check_achievements(self, stats, player, level):
        """Check if any achievements should be unlocked"""
        # Speedrunner: Complete a level in under 30 seconds
        if len(stats.level_times) > 0:
            last_time = stats.level_times[-1]
            if last_time < 1800:  # 30 seconds * 60 frames
                self.unlock('speedrunner')
        
        # Flawless: Complete the game without dying
        if stats.deaths == 0 and len(stats.level_times) >= 5:  # Adjust based on total levels
            self.unlock('flawless')
        
        # Collector: Collect all snowmen in the game
        if stats.snowmen_collected_total >= 20:  # Adjust based on total snowmen
            self.unlock('collector')
        
        # Survivor: Complete a level with less than 20% temperature
        if player.temperature < MAX_TEMP * 0.2:
            self.unlock('survivor')
    
    def update(self):
        """Update notification timers"""
        for notification in self.notifications[:]:
            notification['timer'] -= 1
            if notification['timer'] <= 0:
                self.notifications.remove(notification)
    
    def draw_notifications(self, screen):
        """Draw achievement notifications"""
        y_offset = 100
        for notification in self.notifications:
            # Calculate alpha based on timer (fade out in last 30 frames)
            alpha = min(255, notification['timer'] * 8.5) if notification['timer'] < 30 else 255
            
            # Create notification surface
            notif_width = 400
            notif_height = 80
            notif_x = SCREEN_WIDTH // 2 - notif_width // 2
            notif_y = y_offset
            
            # Background
            bg_surface = pygame.Surface((notif_width, notif_height), pygame.SRCALPHA)
            pygame.draw.rect(bg_surface, (30, 30, 30, int(alpha * 0.9)), bg_surface.get_rect(), border_radius=15)
            pygame.draw.rect(bg_surface, (255, 215, 0, alpha), bg_surface.get_rect(), 3, border_radius=15)
            screen.blit(bg_surface, (notif_x, notif_y))
            
            # Icon
            font_icon = pygame.font.Font(None, 64)
            icon = font_icon.render(notification['icon'], True, (255, 215, 0, alpha))
            screen.blit(icon, (notif_x + 20, notif_y + 10))
            
            # Text
            font_title = pygame.font.Font(None, 36)
            font_desc = pygame.font.Font(None, 24)
            
            title_surface = font_title.render("Achievement Unlocked!", True, (255, 215, 0))
            title_surface.set_alpha(alpha)
            screen.blit(title_surface, (notif_x + 90, notif_y + 15))
            
            name_surface = font_desc.render(notification['name'], True, (255, 255, 255))
            name_surface.set_alpha(alpha)
            screen.blit(name_surface, (notif_x + 90, notif_y + 45))
            
            y_offset += 90
    
    def get_unlocked_count(self):
        """Get number of unlocked achievements"""
        return sum(1 for ach in self.achievements.values() if ach['unlocked'])
    
    def get_total_count(self):
        """Get total number of achievements"""
        return len(self.achievements)
    
    def reset(self):
        """Reset all achievements (for new game)"""
        for achievement in self.achievements.values():
            achievement['unlocked'] = False
        self.notifications.clear()