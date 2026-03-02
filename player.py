import pygame
from constants import *

class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.form = FORM_CUBE
        self.temperature = MAX_TEMP
        self.moving = False
        self.detected = False
        self.particle_timer = 0
        self.snowmen_collected = 0
        self.collection_radius = 50
        
    def get_properties(self):
        """Get current form properties"""
        return FORM_PROPERTIES[self.form]
    
    def change_form(self, new_form, particle_system=None):
        """Switch to a different form"""
        if new_form in FORM_PROPERTIES and new_form != self.form:
            self.form = new_form
            print(f"Changed to {new_form} form!")
            if particle_system:
                color = FORM_PROPERTIES[new_form]["color"]
                particle_system.emit_form_change(self.x, self.y, color, 15)
    
    def collect_snowman(self, snowman_pos, particle_system=None):
        """Check if player can collect a snowman"""
        dist = ((self.x - snowman_pos[0])**2 + (self.y - snowman_pos[1])**2)**0.5
        if dist < self.collection_radius:
            if particle_system:
                particle_system.emit_snow(snowman_pos[0], snowman_pos[1], 25)
            return True
        return False
    
    def update(self, keys, dt, walls, particle_system=None):
        """Update player position and state"""
        props = self.get_properties()
        speed = props["speed"]
        
        # Movement
        dx = 0
        dy = 0
        self.moving = False
        
        if keys[pygame.K_w]:
            dy -= speed
            self.moving = True
        if keys[pygame.K_s]:
            dy += speed
            self.moving = True
        if keys[pygame.K_a]:
            dx -= speed
            self.moving = True
        if keys[pygame.K_d]:
            dx += speed
            self.moving = True
        
        # Collision detection with walls
        new_x = self.x + dx
        new_y = self.y + dy
        
        collision = False
        player_size = props["size"]
        
        for wall in walls:
            wall_x = wall[0] * TILE_SIZE + TILE_SIZE // 2
            wall_y = wall[1] * TILE_SIZE + TILE_SIZE // 2
            
            if (abs(new_x - wall_x) < TILE_SIZE // 2 + player_size // 2 and
                abs(new_y - wall_y) < TILE_SIZE // 2 + player_size // 2):
                collision = True
                break
        
        if not collision:
            self.x = new_x
            self.y = new_y
        
        # Temperature drain
        self.temperature -= props["temp_drain"] * dt
        self.temperature = max(0, min(MAX_TEMP, self.temperature))
        
        # Particle effects
        if particle_system:
            self.particle_timer += dt
            
            if self.moving and self.particle_timer > 5:
                self.particle_timer = 0
                
                if self.form == FORM_CUBE:
                    particle_system.emit_snow(self.x, self.y, 2)
                elif self.form == FORM_PUDDLE:
                    particle_system.emit_melt(self.x, self.y, 1)
            
            # Low temperature warning particles
            if self.temperature < 25 and self.particle_timer % 10 < 1:
                particle_system.emit_melt(self.x, self.y, 1)
    
    def draw(self, screen):
        """Draw the player based on current form"""
        props = self.get_properties()
        size = props["size"]
        color = props["color"]
        
        # Flash red when low temperature
        if self.temperature < 25:
            flash = int((self.temperature / 25) * 255)
            color = (255, flash, flash)
        
        if self.form == FORM_CUBE:
            # Draw ice cube with shimmer
            pygame.draw.rect(screen, color, 
                           (int(self.x - size//2), int(self.y - size//2), size, size))
            # Shine effect
            pygame.draw.rect(screen, (255, 255, 255), 
                           (int(self.x - size//2 + 3), int(self.y - size//2 + 3), 
                            size//2, size//2), 0)
            # Outline
            pygame.draw.rect(screen, (0, 0, 0), 
                           (int(self.x - size//2), int(self.y - size//2), size, size), 3)
        
        elif self.form == FORM_SNOWMAN:
            # Draw snowman (two circles + hat)
            # Bottom ball
            pygame.draw.circle(screen, color, (int(self.x), int(self.y + 8)), 18)
            pygame.draw.circle(screen, (0, 0, 0), (int(self.x), int(self.y + 8)), 18, 2)
            # Top ball
            pygame.draw.circle(screen, color, (int(self.x), int(self.y - 9)), 14)
            pygame.draw.circle(screen, (0, 0, 0), (int(self.x), int(self.y - 9)), 14, 2)
            # Hat
            pygame.draw.rect(screen, (51, 51, 51), 
                           (int(self.x - 12), int(self.y - 23), 24, 4))
            pygame.draw.rect(screen, (51, 51, 51), 
                           (int(self.x - 9), int(self.y - 33), 18, 10))
            # Eyes
            pygame.draw.rect(screen, (0, 0, 0), (int(self.x - 5), int(self.y - 12), 3, 3))
            pygame.draw.rect(screen, (0, 0, 0), (int(self.x + 2), int(self.y - 12), 3, 3))
            # Button
            pygame.draw.rect(screen, (0, 0, 0), (int(self.x - 2), int(self.y + 3), 3, 3))
        
        elif self.form == FORM_ICICLE:
            # Draw icicle (triangle pointing down)
            points = [
                (int(self.x), int(self.y - 22)),
                (int(self.x - 9), int(self.y + 22)),
                (int(self.x + 9), int(self.y + 22))
            ]
            pygame.draw.polygon(screen, color, points)
            pygame.draw.polygon(screen, (0, 0, 0), points, 3)
            # Shine effect
            shine_points = [
                (int(self.x - 3), int(self.y - 15)),
                (int(self.x - 5), int(self.y + 15)),
                (int(self.x), int(self.y + 15))
            ]
            pygame.draw.polygon(screen, (255, 255, 255), shine_points)
        
        elif self.form == FORM_PUDDLE:
            # Draw puddle (ellipse)
            pygame.draw.ellipse(screen, color, 
                              (int(self.x - size * 1.5), int(self.y - size//2), 
                               int(size * 3), size))
            # Shine effect
            pygame.draw.ellipse(screen, (255, 255, 255), 
                              (int(self.x - 12), int(self.y - 8), 24, 12))