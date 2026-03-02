import pygame
import sys
from constants import *
from player import Player
from enemy import Enemy, HeatBot
from particles import ParticleSystem
from menu import MainMenu
from audio_manager import AudioManager
from settings import SettingsMenu
from minimap import Minimap
from stats import StatsTracker
from achievements import AchievementManager
import level

class Game:
    def __init__(self):
        pygame.init()
        self.fullscreen = False
        self.borderless = False
        self.setup_display()
        pygame.display.set_caption("🧊 ICECAPER")
        self.clock = pygame.time.Clock()
        self.running = True
        self.game_state = 'menu'
        self.current_level_index = 0
        self.particles = ParticleSystem()
        self.ambient_particle_timer = 0
        self.audio = AudioManager()
        self.menu = MainMenu(self.screen, self.audio)
        self.settings_menu = SettingsMenu(self.screen, self.audio)
        self.footstep_timer = 0
        self.exit_message_timer = 0
        self.stats = StatsTracker()
        self.achievements = AchievementManager(self.audio)
        self.minimap = None
        self.show_minimap = True
        
    def setup_display(self):
        if self.fullscreen:
            self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.FULLSCREEN)
        elif self.borderless:
            self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.NOFRAME)
        else:
            self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    
    def toggle_fullscreen(self):
        self.fullscreen = not self.fullscreen
        self.borderless = False
        self.setup_display()
        self.menu.screen = self.screen
        self.settings_menu.screen = self.screen
    
    def toggle_borderless(self):
        self.borderless = not self.borderless
        self.fullscreen = False
        self.setup_display()
        self.menu.screen = self.screen
        self.settings_menu.screen = self.screen
        
    def load_level(self, level_index):
        level_data = level.LEVELS[level_index]
        self.level = level.Level(level_data)
        start_x = level_data["player_start"][0] * TILE_SIZE + TILE_SIZE // 2
        start_y = level_data["player_start"][1] * TILE_SIZE + TILE_SIZE // 2
        self.player = Player(start_x, start_y)
        self.player.snowmen_collected = 0
        self.enemies = []
        for enemy_data in level_data["enemies"]:
            enemy_type = enemy_data.get("type", "patrol")
            enemy = Enemy(enemy_data["x"], enemy_data["y"], enemy_data["patrol"], enemy_data["speed"], enemy_type)
            self.enemies.append(enemy)
        # Ensure the Level instance references the Enemy objects (used by Minimap)
        self.level.enemies = self.enemies
        self.heat_bots = []
        if "heat_bots" in level_data:
            for bot_data in level_data["heat_bots"]:
                bot = HeatBot(bot_data["x"], bot_data["y"], bot_data["patrol"])
                self.heat_bots.append(bot)
        self.particles.clear()
        self.footstep_timer = 0
        self.exit_message_timer = 0
        # Create minimap (Level now contains enemy objects)
        self.minimap = Minimap(self.level, self.player)
        self.stats.start_level()
        self.game_state = 'playing'
        print(f"Loaded: {self.level.name}")
        print(f"Snowmen to collect: {self.level.total_snowmen}")
        
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_F11:
                    self.toggle_fullscreen()
                elif event.key == pygame.K_F10:
                    self.toggle_borderless()
            
            if self.game_state == 'menu':
                result = self.menu.handle_event(event)
                if result == 'Start Game':
                    self.menu.start_cutscene()
                elif result == 'Settings':
                    self.game_state = 'settings'
                elif result == 'Credits':
                    self.menu.state = 'credits'
                elif result == 'Quit':
                    self.running = False
            
            elif self.game_state == 'settings':
                result = self.settings_menu.handle_event(event)
                if result == 'back':
                    self.game_state = 'menu'
                    self.menu.state = 'main'
            
            elif self.game_state == 'playing':
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_1:
                        self.player.change_form(FORM_CUBE, self.particles)
                        self.audio.play_sfx('form_change')
                        self.stats.record_form_change()
                    elif event.key == pygame.K_2:
                        self.player.change_form(FORM_SNOWMAN, self.particles)
                        self.audio.play_sfx('form_change')
                        self.stats.record_form_change()
                    elif event.key == pygame.K_3:
                        self.player.change_form(FORM_ICICLE, self.particles)
                        self.audio.play_sfx('form_change')
                        self.stats.record_form_change()
                    elif event.key == pygame.K_4:
                        self.player.change_form(FORM_PUDDLE, self.particles)
                        self.audio.play_sfx('form_change')
                        self.stats.record_form_change()
                    elif event.key == pygame.K_m:
                        self.show_minimap = not self.show_minimap
                        self.audio.play_sfx('menu_select')
                    elif event.key == pygame.K_ESCAPE:
                        self.game_state = 'paused'
            
            elif self.game_state == 'paused':
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE or event.key == pygame.K_SPACE:
                        self.game_state = 'playing'
                        self.audio.play_sfx('menu_select')
                    elif event.key == pygame.K_q:
                        self.game_state = 'menu'
                        self.menu.state = 'main'
                        self.audio.play_sfx('menu_select')
            
            elif self.game_state == 'game_over':
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:
                        self.load_level(self.current_level_index)
                        self.audio.play_sfx('menu_select')
                    elif event.key == pygame.K_q:
                        self.game_state = 'menu'
                        self.menu.state = 'main'
                        self.audio.play_sfx('menu_select')
            
            elif self.game_state == 'level_complete':
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        if self.current_level_index < len(level.LEVELS) - 1:
                            self.current_level_index += 1
                            self.load_level(self.current_level_index)
                            self.audio.play_sfx('menu_select')
                        else:
                            self.game_state = 'victory'
                            self.audio.play_sfx('level_complete')
            
            elif self.game_state == 'victory':
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE or event.key == pygame.K_RETURN:
                        self.game_state = 'menu'
                        self.menu.state = 'main'
                        self.current_level_index = 0
                        self.stats.reset()
                        self.audio.play_sfx('menu_select')
    
    def update(self, dt):
        if self.game_state == 'menu':
            if self.audio.current_music != 'assets/menu_music.wav':
                self.audio.play_music('assets/menu_music.wav')
            result = self.menu.update()
            if result == 'Start Game':
                self.current_level_index = 0
                self.stats.reset()
                self.load_level(0)
            return
        
        if self.game_state == 'settings':
            return
        
        if self.game_state == 'playing':
            if self.audio.current_music != 'assets/game_music.wav':
                self.audio.play_music('assets/game_music.wav')
            self.achievements.update()
        
        if self.game_state != 'playing':
            self.particles.update(dt)
            return
        
        keys = pygame.key.get_pressed()
        self.player.update(keys, dt, self.level.walls, self.particles)
        
        if self.player.moving:
            self.footstep_timer += dt
            if self.footstep_timer > 15:
                self.footstep_timer = 0
                self.audio.play_sfx('footstep')
        
        for i, snowman in enumerate(self.level.collectible_snowmen):
            if i not in self.level.collected_snowmen:
                snowman_x = snowman[0] * TILE_SIZE + TILE_SIZE // 2
                snowman_y = snowman[1] * TILE_SIZE + TILE_SIZE // 2
                if self.player.collect_snowman((snowman_x, snowman_y), self.particles):
                    self.level.collected_snowmen.append(i)
                    self.player.snowmen_collected += 1
                    self.stats.record_snowman()
                    self.audio.play_sfx('cold_vent')
                    print(f"Collected {self.player.snowmen_collected}/{self.level.total_snowmen} snowmen!")
        
        for enemy in self.enemies:
            if enemy.update(dt, self.player):
                if not self.player.detected:
                    self.player.detected = True
                    self.particles.emit_detection(self.player.x, self.player.y, 15)
                    self.audio.play_sfx('detected')
        
        for bot in self.heat_bots:
            bot.update(dt, self.player)
        
        self.particles.update(dt)
        
        self.ambient_particle_timer += dt
        if self.ambient_particle_timer > 3:
            self.ambient_particle_timer = 0
            for vent in self.level.cold_vents:
                vx = vent[0] * TILE_SIZE + TILE_SIZE // 2
                vy = vent[1] * TILE_SIZE + TILE_SIZE // 2
                self.particles.emit_cold_sparkle(vx, vy, 2)
            for heat in self.level.heat_sources:
                hx = heat[0] * TILE_SIZE + TILE_SIZE // 2
                hy = heat[1] * TILE_SIZE + TILE_SIZE // 2
                self.particles.emit_heat_wave(hx, hy, 2)
        
        for vent in self.level.cold_vents:
            vent_x = vent[0] * TILE_SIZE + TILE_SIZE // 2
            vent_y = vent[1] * TILE_SIZE + TILE_SIZE // 2
            dist = ((self.player.x - vent_x)**2 + (self.player.y - vent_y)**2)**0.5
            if dist < COLD_VENT_RANGE:
                self.player.temperature = min(MAX_TEMP, self.player.temperature + COLD_VENT_HEAL_RATE * dt)
        
        for heat in self.level.heat_sources:
            heat_x = heat[0] * TILE_SIZE + TILE_SIZE // 2
            heat_y = heat[1] * TILE_SIZE + TILE_SIZE // 2
            dist = ((self.player.x - heat_x)**2 + (self.player.y - heat_y)**2)**0.5
            if dist < HEAT_SOURCE_RANGE:
                self.player.temperature -= HEAT_DAMAGE_RATE * dt
        
        exit_x = self.level.exit_pos[0] * TILE_SIZE + TILE_SIZE // 2
        exit_y = self.level.exit_pos[1] * TILE_SIZE + TILE_SIZE // 2
        dist = ((self.player.x - exit_x)**2 + (self.player.y - exit_y)**2)**0.5
        if dist < 45:
            if self.player.snowmen_collected >= self.level.total_snowmen:
                level_time = self.stats.complete_level()
                print(f"LEVEL COMPLETE in {self.stats.format_time(level_time)}!")
                self.game_state = 'level_complete'
                self.particles.emit_snow(self.player.x, self.player.y, 20)
                self.audio.play_sfx('level_complete')
                self.achievements.check_achievements(self.stats, self.player, self.level)
            else:
                self.exit_message_timer = 60
        
        if self.exit_message_timer > 0:
            self.exit_message_timer -= 1
        
        if self.player.detected:
            print("CAUGHT!")
            self.stats.record_death()
            self.game_state = 'game_over'
        elif self.player.temperature <= 0:
            print("MELTED!")
            self.particles.emit_melt(self.player.x, self.player.y, 20)
            self.stats.record_death()
            self.game_state = 'game_over'
    
    def draw(self):
        if self.game_state == 'menu':
            self.menu.draw()
        elif self.game_state == 'settings':
            self.screen.fill(BACKGROUND)
            self.settings_menu.draw()
        else:
            self.screen.fill(BACKGROUND)
            self.level.draw(self.screen)
            for bot in self.heat_bots:
                bot.draw(self.screen)
            for enemy in self.enemies:
                enemy.draw(self.screen)
            self.particles.draw(self.screen)
            self.player.draw(self.screen)
            self.draw_ui()
            if self.game_state == 'paused':
                self.draw_paused()
            elif self.game_state == 'game_over':
                self.draw_game_over()
            elif self.game_state == 'level_complete':
                self.draw_level_complete()
            elif self.game_state == 'victory':
                self.draw_victory()
        pygame.display.flip()
    
    def draw_paused(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        pygame.draw.rect(overlay, (0, 0, 0, 150), (0, 0, SCREEN_WIDTH, SCREEN_HEIGHT))
        self.screen.blit(overlay, (0, 0))
        font_big = pygame.font.Font(None, 120)
        font_small = pygame.font.Font(None, 60)
        title = font_big.render("PAUSED", True, (255, 255, 255))
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 100))
        self.screen.blit(title, title_rect)
        resume = font_small.render("Press ESC to Resume", True, (200, 200, 200))
        resume_rect = resume.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 40))
        self.screen.blit(resume, resume_rect)
        quit_text = font_small.render("Press Q to Quit to Menu", True, (200, 200, 200))
        quit_rect = quit_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 120))
        self.screen.blit(quit_text, quit_rect)
    
    def draw_victory(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        pygame.draw.rect(overlay, (0, 0, 0, 200), (0, 0, SCREEN_WIDTH, SCREEN_HEIGHT))
        self.screen.blit(overlay, (0, 0))
        font_big = pygame.font.Font(None, 140)
        font_med = pygame.font.Font(None, 80)
        font_small = pygame.font.Font(None, 56)
        font_stats = pygame.font.Font(None, 40)
        title = font_big.render("YOU ESCAPED!", True, (100, 255, 255))
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 280))
        self.screen.blit(title, title_rect)
        msg1 = font_med.render("Cube reached the Arctic!", True, (255, 255, 255))
        msg1_rect = msg1.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 140))
        self.screen.blit(msg1, msg1_rect)
        msg2 = font_small.render("Finally... home.", True, (200, 200, 200))
        msg2_rect = msg2.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
        self.screen.blit(msg2, msg2_rect)
        snowflake = font_big.render("❄️", True, (255, 255, 255))
        snowflake_rect = snowflake.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 80))
        self.screen.blit(snowflake, snowflake_rect)
        stats_y = SCREEN_HEIGHT // 2 + 200
        total_time_text = f"Total Time: {self.stats.format_time(self.stats.total_time)}"
        stats_text = font_stats.render(total_time_text, True, (200, 220, 240))
        stats_rect = stats_text.get_rect(center=(SCREEN_WIDTH // 2, stats_y))
        self.screen.blit(stats_text, stats_rect)
        deaths_text = f"Deaths: {self.stats.deaths}"
        deaths_render = font_stats.render(deaths_text, True, (200, 220, 240))
        deaths_rect = deaths_render.get_rect(center=(SCREEN_WIDTH // 2, stats_y + 50))
        self.screen.blit(deaths_render, deaths_rect)
        snowmen_text = f"Snowmen: {self.stats.snowmen_collected_total}"
        snowmen_render = font_stats.render(snowmen_text, True, (200, 220, 240))
        snowmen_rect = snowmen_render.get_rect(center=(SCREEN_WIDTH // 2, stats_y + 100))
        self.screen.blit(snowmen_render, snowmen_rect)
        achievement_text = f"Achievements: {self.achievements.get_unlocked_count()}/{self.achievements.get_total_count()}"
        achievement_render = font_stats.render(achievement_text, True, (255, 215, 0))
        achievement_rect = achievement_render.get_rect(center=(SCREEN_WIDTH // 2, stats_y + 150))
        self.screen.blit(achievement_render, achievement_rect)
        thanks = font_small.render("Thanks for playing ICECAPER!", True, (150, 200, 255))
        thanks_rect = thanks.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 140))
        self.screen.blit(thanks, thanks_rect)
        return_text = font_small.render("Press SPACE to return to menu", True, (100, 150, 200))
        return_rect = return_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 70))
        self.screen.blit(return_text, return_rect)
    
    def draw_game_over(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        pygame.draw.rect(overlay, (0, 0, 0, 180), (0, 0, SCREEN_WIDTH, SCREEN_HEIGHT))
        self.screen.blit(overlay, (0, 0))
        font_big = pygame.font.Font(None, 120)
        font_small = pygame.font.Font(None, 60)
        if self.player.detected:
            text = font_big.render("CAUGHT!", True, (255, 100, 100))
            subtext = font_small.render("Scientists found you!", True, (255, 255, 255))
        else:
            text = font_big.render("MELTED!", True, (255, 100, 100))
            subtext = font_small.render("You ran out of temperature!", True, (255, 255, 255))
        text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 80))
        subtext_rect = subtext.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 30))
        self.screen.blit(text, text_rect)
        self.screen.blit(subtext, subtext_rect)
        restart_text = font_small.render("Press R to Restart", True, (200, 200, 200))
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 130))
        self.screen.blit(restart_text, restart_rect)
        quit_text = font_small.render("Press Q to Quit to Menu", True, (150, 150, 150))
        quit_rect = quit_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 200))
        self.screen.blit(quit_text, quit_rect)
    
    def draw_level_complete(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        pygame.draw.rect(overlay, (0, 0, 0, 180), (0, 0, SCREEN_WIDTH, SCREEN_HEIGHT))
        self.screen.blit(overlay, (0, 0))
        font_big = pygame.font.Font(None, 120)
        font_small = pygame.font.Font(None, 60)
        font_time = pygame.font.Font(None, 48)
        text = font_big.render("LEVEL COMPLETE!", True, (100, 255, 100))
        text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 120))
        self.screen.blit(text, text_rect)
        if len(self.stats.level_times) > 0:
            last_time = self.stats.level_times[-1]
            time_text = f"Time: {self.stats.format_time(last_time)}"
            time_render = font_time.render(time_text, True, (255, 255, 100))
            time_rect = time_render.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 30))
            self.screen.blit(time_render, time_rect)
        if self.current_level_index < len(level.LEVELS) - 1:
            next_text = font_small.render("Press SPACE for next level", True, (255, 255, 255))
        else:
            next_text = font_small.render("Press SPACE to finish!", True, (255, 255, 100))
        next_rect = next_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 60))
        self.screen.blit(next_text, next_rect)
    
    def draw_ui(self):
        bar_width = 320
        bar_height = 32
        bar_x = 40
        bar_y = 40
        pygame.draw.rect(self.screen, (0, 0, 0), (bar_x - 4, bar_y - 4, bar_width + 8, bar_height + 8))
        temp_percent = self.player.temperature / MAX_TEMP
        if temp_percent > 0.5:
            temp_color = COLD_VENT
        elif temp_percent > 0.25:
            temp_color = (255, 152, 0)
        else:
            temp_color = HEAT_SOURCE
        pygame.draw.rect(self.screen, temp_color, (bar_x, bar_y, int(bar_width * temp_percent), bar_height))
        pygame.draw.rect(self.screen, (255, 255, 255), (bar_x, bar_y, bar_width, bar_height), 3)
        font = pygame.font.Font(None, 28)
        text = font.render("❄️ TEMPERATURE", True, (255, 255, 255))
        self.screen.blit(text, (bar_x + 10, bar_y - 32))
        form_y = bar_y + 50
        pygame.draw.rect(self.screen, (0, 0, 0), (bar_x - 4, form_y - 4, bar_width + 8, 48))
        form_names = {FORM_CUBE: "1-Ice Cube", FORM_SNOWMAN: "2-Snowman", FORM_ICICLE: "3-Icicle", FORM_PUDDLE: "4-Puddle"}
        font_form = pygame.font.Font(None, 32)
        text = font_form.render(f"FORM: {form_names[self.player.form]}", True, (255, 255, 255))
        self.screen.blit(text, (bar_x + 10, form_y + 10))
        collection_y = form_y + 60
        pygame.draw.rect(self.screen, (0, 0, 0), (bar_x - 4, collection_y - 4, bar_width + 8, 52))
        icon_x = bar_x + 15
        icon_y = collection_y + 26
        pygame.draw.circle(self.screen, (255, 255, 255), (icon_x, icon_y + 3), 8)
        pygame.draw.circle(self.screen, (255, 255, 255), (icon_x, icon_y - 4), 6)
        pygame.draw.rect(self.screen, (51, 51, 51), (icon_x - 5, icon_y - 10, 10, 2))
        collection_text = f"{self.player.snowmen_collected}/{self.level.total_snowmen}"
        font_collect = pygame.font.Font(None, 40)
        text = font_collect.render(collection_text, True, (255, 255, 100))
        self.screen.blit(text, (bar_x + 45, collection_y + 10))
        font_label = pygame.font.Font(None, 28)
        label = font_label.render("Snowmen", True, (200, 200, 200))
        self.screen.blit(label, (bar_x + 135, collection_y + 16))
        level_box_y = collection_y + 70
        pygame.draw.rect(self.screen, (0, 0, 0), (bar_x - 4, level_box_y - 4, bar_width + 8, 80))
        font_level = pygame.font.Font(None, 36)
        title = font_level.render(f"Level {self.current_level_index + 1}/{len(level.LEVELS)}: {self.level.name}", True, (255, 255, 255))
        self.screen.blit(title, (bar_x + 10, level_box_y + 10))
        font_tutorial = pygame.font.Font(None, 24)
        tutorial = font_tutorial.render(self.level.tutorial, True, (200, 200, 200))
        self.screen.blit(tutorial, (bar_x + 10, level_box_y + 45))
        timer_y = level_box_y + 90
        pygame.draw.rect(self.screen, (0, 0, 0), (bar_x - 4, timer_y - 4, bar_width + 8, 48))
        current_time = self.stats.get_current_level_time()
        time_text = self.stats.format_time(current_time)
        font_timer = pygame.font.Font(None, 40)
        timer_render = font_timer.render(f"⏱️ {time_text}", True, (255, 255, 255))
        self.screen.blit(timer_render, (bar_x + 10, timer_y + 8))
        if self.show_minimap and self.minimap:
            self.minimap.draw(self.screen)
        self.achievements.draw_notifications(self.screen)
        if self.exit_message_timer > 0:
            font_msg = pygame.font.Font(None, 64)
            msg = font_msg.render("Collect all snowmen first!", True, (255, 100, 100))
            msg_rect = msg.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 250))
            bg_surface = pygame.Surface((msg.get_width() + 60, msg.get_height() + 30), pygame.SRCALPHA)
            pygame.draw.rect(bg_surface, (0, 0, 0, 220), bg_surface.get_rect(), border_radius=15)
            self.screen.blit(bg_surface, (msg_rect.x - 30, msg_rect.y - 15))
            self.screen.blit(msg, msg_rect)
        font_tiny = pygame.font.Font(None, 24)
        f11_text = font_tiny.render("F11: Fullscreen | F10: Borderless | M: Map", True, (150, 150, 150))
        self.screen.blit(f11_text, (20, SCREEN_HEIGHT - 35))
    
    def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 16.67
            self.handle_events()
            self.update(dt)
            self.draw()
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = Game()
    game.run()