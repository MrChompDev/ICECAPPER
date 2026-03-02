import pygame
import random
import math

class Particle:
    def __init__(self, x, y, color, velocity, lifetime, size=3):
        self.x = x
        self.y = y
        self.vx, self.vy = velocity
        self.color = color
        self.lifetime = lifetime
        self.max_lifetime = lifetime
        self.size = size
        self.alpha = 255
        
    def update(self, dt):
        self.x += self.vx
        self.y += self.vy
        self.lifetime -= dt
        self.alpha = int(255 * (self.lifetime / self.max_lifetime))
        
    def is_dead(self):
        return self.lifetime <= 0
    
    def draw(self, screen):
        if self.alpha > 0:
            color = (*self.color[:3], min(255, self.alpha))
            surf = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
            pygame.draw.circle(surf, color, (self.size, self.size), self.size)
            screen.blit(surf, (int(self.x - self.size), int(self.y - self.size)))


class ParticleSystem:
    def __init__(self):
        self.particles = []
    
    def emit_snow(self, x, y, count=5):
        """Emit snowflake particles"""
        for _ in range(count):
            angle = random.uniform(0, math.pi * 2)
            speed = random.uniform(0.5, 2)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed - 1  # Slight upward bias
            color = (255, 255, 255)
            lifetime = random.uniform(20, 40)
            size = random.randint(2, 4)
            self.particles.append(Particle(x, y, color, (vx, vy), lifetime, size))
    
    def emit_cold_sparkle(self, x, y, count=3):
        """Emit cold vent sparkles"""
        for _ in range(count):
            angle = random.uniform(0, math.pi * 2)
            speed = random.uniform(0.3, 1.5)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            color = (0, 188, 212)
            lifetime = random.uniform(30, 50)
            size = random.randint(2, 3)
            self.particles.append(Particle(x, y, color, (vx, vy), lifetime, size))
    
    def emit_heat_wave(self, x, y, count=3):
        """Emit heat particles"""
        for _ in range(count):
            angle = random.uniform(-math.pi/4, math.pi/4)  # Upward
            speed = random.uniform(0.5, 1.5)
            vx = math.cos(angle) * speed * 0.3
            vy = -abs(math.sin(angle) * speed)  # Always upward
            color = random.choice([(255, 87, 34), (255, 152, 0)])
            lifetime = random.uniform(20, 35)
            size = random.randint(2, 4)
            self.particles.append(Particle(x, y, color, (vx, vy), lifetime, size))
    
    def emit_melt(self, x, y, count=8):
        """Emit melting particles"""
        for _ in range(count):
            angle = random.uniform(0, math.pi * 2)
            speed = random.uniform(1, 3)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            color = (128, 216, 255)
            lifetime = random.uniform(15, 30)
            size = random.randint(2, 5)
            self.particles.append(Particle(x, y, color, (vx, vy), lifetime, size))
    
    def emit_detection(self, x, y, count=10):
        """Emit detection alert particles"""
        for _ in range(count):
            angle = random.uniform(0, math.pi * 2)
            speed = random.uniform(2, 4)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            color = (255, 0, 0)
            lifetime = random.uniform(10, 20)
            size = random.randint(3, 5)
            self.particles.append(Particle(x, y, color, (vx, vy), lifetime, size))
    
    def emit_form_change(self, x, y, color, count=12):
        """Emit form change particles"""
        for _ in range(count):
            angle = random.uniform(0, math.pi * 2)
            speed = random.uniform(2, 4)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            lifetime = random.uniform(15, 25)
            size = random.randint(2, 4)
            self.particles.append(Particle(x, y, color, (vx, vy), lifetime, size))
    
    def update(self, dt):
        """Update all particles"""
        for particle in self.particles[:]:
            particle.update(dt)
            if particle.is_dead():
                self.particles.remove(particle)
    
    def draw(self, screen):
        """Draw all particles"""
        for particle in self.particles:
            particle.draw(screen)
    
    def clear(self):
        """Clear all particles"""
        self.particles.clear()