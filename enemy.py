import pygame
import math
from constants import *

class Enemy:
    def __init__(self, x, y, patrol_points, speed=1.0, enemy_type='patrol'):
        self.x = x
        self.y = y
        self.patrol_points = patrol_points
        self.patrol_index = 0
        self.speed = speed
        self.base_speed = speed
        self.vision_angle = 0
        self.vision_range = 150
        self.vision_cone = math.pi / 3  # 60 degrees
        self.state = 'patrol'  # patrol, alert, chase
        self.alert_timer = 0
        self.alert_duration = 2.0  # seconds
        self.last_seen_pos = None
        self.enemy_type = enemy_type  # 'patrol' or 'searcher'
        self.rotation_speed = 0.02  # For searcher type
        
    def update(self, dt, player):
        """Update enemy behavior"""
        # Update alert timer
        if self.alert_timer > 0:
            self.alert_timer -= dt / 60.0  # Convert frame time to seconds
            if self.alert_timer <= 0:
                self.state = 'patrol'
        
        # Different behaviors based on type
        if self.enemy_type == 'searcher':
            self.update_searcher(dt)
        else:
            self.update_patrol(dt)
        
        # Check if player is in vision cone
        detected = self.can_see_player(player)
        
        if detected:
            self.state = 'chase'
            self.alert_timer = self.alert_duration
            self.last_seen_pos = (player.x, player.y)
            return True
        elif self.state == 'chase' and self.alert_timer > 0:
            # Still in chase mode, move toward last seen position
            if self.last_seen_pos:
                dx = self.last_seen_pos[0] - self.x
                dy = self.last_seen_pos[1] - self.y
                dist = math.sqrt(dx * dx + dy * dy)
                if dist > 5:
                    self.x += (dx / dist) * self.speed * 1.5  # Chase faster
                    self.y += (dy / dist) * self.speed * 1.5
                    self.vision_angle = math.atan2(dy, dx)
        
        return False
    
    def update_patrol(self, dt):
        """Standard patrol behavior"""
        target = self.patrol_points[self.patrol_index]
        target_x, target_y = target[0], target[1]
        
        dx = target_x - self.x
        dy = target_y - self.y
        distance = math.sqrt(dx * dx + dy * dy)
        
        if distance < 5:
            self.patrol_index = (self.patrol_index + 1) % len(self.patrol_points)
        else:
            self.x += (dx / distance) * self.speed
            self.y += (dy / distance) * self.speed
            self.vision_angle = math.atan2(dy, dx)
    
    def update_searcher(self, dt):
        """Searcher stays in place and rotates vision"""
        # Stay at first patrol point
        target = self.patrol_points[0]
        self.x = target[0]
        self.y = target[1]
        
        # Rotate vision cone
        self.vision_angle += self.rotation_speed
        if self.vision_angle > math.pi * 2:
            self.vision_angle -= math.pi * 2
    
    def can_see_player(self, player):
        """Check if player is visible in vision cone"""
        dx = player.x - self.x
        dy = player.y - self.y
        distance = math.sqrt(dx * dx + dy * dy)
        
        if distance > self.vision_range:
            return False
        
        angle_to_player = math.atan2(dy, dx)
        angle_diff = angle_to_player - self.vision_angle
        
        # Normalize angle
        while angle_diff > math.pi:
            angle_diff -= 2 * math.pi
        while angle_diff < -math.pi:
            angle_diff += 2 * math.pi
        
        if abs(angle_diff) < self.vision_cone / 2:
            # Detection based on form
            if player.form == FORM_CUBE:
                return True
            elif player.form == FORM_SNOWMAN and player.moving:
                return True
            elif player.form == FORM_PUDDLE:
                # Puddle is hard to see
                return distance < 50
            elif player.form == FORM_ICICLE:
                # Icicle only detected when very close
                return distance < 30
        
        return False
    
    def draw(self, screen):
        """Draw the scientist enemy"""
        # Draw vision cone first
        self.draw_vision_cone(screen)
        
        # Choose color based on state
        body_color = (255, 255, 255)  # Normal white
        if self.state == 'chase':
            body_color = (255, 200, 200)  # Red tint when chasing
        elif self.state == 'alert':
            body_color = (255, 255, 200)  # Yellow tint when alert
        
        # Draw scientist body
        pygame.draw.rect(screen, body_color, 
                        (int(self.x - 10), int(self.y - 5), 20, 25))
        pygame.draw.rect(screen, (150, 150, 150), 
                        (int(self.x - 10), int(self.y - 5), 20, 25), 2)
        
        # Draw head
        pygame.draw.circle(screen, (255, 219, 172), 
                          (int(self.x), int(self.y - 15)), 8)
        pygame.draw.circle(screen, (0, 0, 0), 
                          (int(self.x), int(self.y - 15)), 8, 1)
        
        # Draw eyes facing direction
        eye_offset_x = int(math.cos(self.vision_angle) * 2)
        eye_offset_y = int(math.sin(self.vision_angle) * 2)
        pygame.draw.rect(screen, (0, 0, 0), 
                        (int(self.x - 3 + eye_offset_x), int(self.y - 16 + eye_offset_y), 2, 2))
        pygame.draw.rect(screen, (0, 0, 0), 
                        (int(self.x + 1 + eye_offset_x), int(self.y - 16 + eye_offset_y), 2, 2))
        
        # Draw arms
        pygame.draw.rect(screen, body_color, 
                        (int(self.x - 15), int(self.y), 5, 15))
        pygame.draw.rect(screen, body_color, 
                        (int(self.x + 10), int(self.y), 5, 15))
        
        # Draw exclamation mark if chasing
        if self.state == 'chase':
            pygame.draw.circle(screen, (255, 0, 0), 
                             (int(self.x), int(self.y - 35)), 3)
            pygame.draw.rect(screen, (255, 0, 0), 
                           (int(self.x - 1), int(self.y - 45), 2, 8))
    
    def draw_vision_cone(self, screen):
        """Draw the vision cone"""
        cone_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        
        # Color based on state
        if self.state == 'chase':
            cone_color = (255, 50, 50, 60)
            edge_color = (255, 50, 50, 150)
        elif self.state == 'alert':
            cone_color = (255, 255, 50, 50)
            edge_color = (255, 255, 50, 120)
        else:
            cone_color = (255, 100, 100, 40)
            edge_color = (255, 100, 100, 100)
        
        # Calculate cone points
        num_points = 20
        points = [(int(self.x), int(self.y))]
        
        for i in range(num_points + 1):
            angle = self.vision_angle - self.vision_cone/2 + (self.vision_cone * i / num_points)
            px = self.x + math.cos(angle) * self.vision_range
            py = self.y + math.sin(angle) * self.vision_range
            points.append((int(px), int(py)))
        
        # Draw cone
        pygame.draw.polygon(cone_surface, cone_color, points)
        pygame.draw.lines(cone_surface, edge_color, False, points, 2)
        
        screen.blit(cone_surface, (0, 0))


class HeatBot:
    """Moving heat source that patrols"""
    def __init__(self, x, y, patrol_points, speed=0.8):
        self.x = x
        self.y = y
        self.patrol_points = patrol_points
        self.patrol_index = 0
        self.speed = speed
        self.heat_range = 100
        self.heat_damage = 0.5
        
    def update(self, dt, player):
        """Update heat bot movement"""
        target = self.patrol_points[self.patrol_index]
        target_x, target_y = target[0], target[1]
        
        dx = target_x - self.x
        dy = target_y - self.y
        distance = math.sqrt(dx * dx + dy * dy)
        
        if distance < 5:
            self.patrol_index = (self.patrol_index + 1) % len(self.patrol_points)
        else:
            self.x += (dx / distance) * self.speed
            self.y += (dy / distance) * self.speed
        
        # Check if player is in heat range
        player_dist = math.sqrt((player.x - self.x)**2 + (player.y - self.y)**2)
        if player_dist < self.heat_range:
            player.temperature -= self.heat_damage * dt
    
    def draw(self, screen):
        """Draw heat bot"""
        # Draw heat glow
        glow_surface = pygame.Surface((self.heat_range * 2, self.heat_range * 2), pygame.SRCALPHA)
        pygame.draw.circle(glow_surface, (255, 87, 34, 30), 
                         (self.heat_range, self.heat_range), self.heat_range)
        screen.blit(glow_surface, 
                   (int(self.x - self.heat_range), int(self.y - self.heat_range)))
        
        # Draw bot body
        pygame.draw.circle(screen, (255, 87, 34), (int(self.x), int(self.y)), 15)
        pygame.draw.circle(screen, (255, 152, 0), (int(self.x), int(self.y)), 15, 3)
        
        # Draw heat waves
        import time
        wave_offset = int(time.time() * 5) % 10
        for i in range(3):
            wave_radius = 20 + i * 8 + wave_offset
            pygame.draw.circle(screen, (255, 100, 0, 100), 
                             (int(self.x), int(self.y)), wave_radius, 2)