import pygame
from utils import resource_path

class AudioManager:
    def __init__(self):
        pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
        self.sfx = {}
        self.current_music = None
        self.music_volume = 0.3
        self.sfx_volume = 0.5
        self.music_enabled = True  # Add this
        self.sfx_enabled = True     # Add this
        
        # Load sound effects using resource_path
        try:
            self.load_sfx('menu_select', 'assets/menu_select.wav')
            self.load_sfx('footstep', 'assets/footstep.wav')
            self.load_sfx('form_change', 'assets/form_change.wav')
            self.load_sfx('detected', 'assets/detected.wav')
            self.load_sfx('cold_vent', 'assets/cold_vent.wav')
            self.load_sfx('level_complete', 'assets/level_complete.wav')
        except Exception as e:
            print(f"Error loading sound effects: {e}")
        
    def load_sfx(self, name, path):
        """Load a sound effect"""
        try:
            full_path = resource_path(path)
            print(f"Loading SFX: {name} from {full_path}")
            self.sfx[name] = pygame.mixer.Sound(full_path)
            self.sfx[name].set_volume(self.sfx_volume if self.sfx_enabled else 0)
        except Exception as e:
            print(f"Could not load sound: {path} - {e}")
    
    def play_sfx(self, name):
        """Play a sound effect"""
        if name in self.sfx and self.sfx_enabled:  # Check if enabled
            try:
                self.sfx[name].play()
            except Exception as e:
                print(f"Error playing sound {name}: {e}")
    
    def play_music(self, path):
        """Play background music"""
        if self.current_music != path:
            try:
                full_path = resource_path(path)
                print(f"Loading music: {full_path}")
                pygame.mixer.music.load(full_path)
                pygame.mixer.music.set_volume(self.music_volume if self.music_enabled else 0)
                pygame.mixer.music.play(-1)
                self.current_music = path
            except Exception as e:
                print(f"Could not load music: {path} - {e}")
    
    def stop_music(self):
        """Stop background music"""
        pygame.mixer.music.stop()
        self.current_music = None
    
    def set_music_volume(self, volume):
        """Set music volume (0.0 to 1.0)"""
        self.music_volume = max(0.0, min(1.0, volume))
        if self.music_enabled:
            pygame.mixer.music.set_volume(self.music_volume)
    
    def set_sfx_volume(self, volume):
        """Set sound effects volume (0.0 to 1.0)"""
        self.sfx_volume = max(0.0, min(1.0, volume))
        if self.sfx_enabled:
            for sound in self.sfx.values():
                sound.set_volume(self.sfx_volume)
    
    def toggle_music(self):
        """Toggle music on/off"""
        self.music_enabled = not self.music_enabled
        if self.music_enabled:
            pygame.mixer.music.set_volume(self.music_volume)
        else:
            pygame.mixer.music.set_volume(0)
    
    def toggle_sfx(self):
        """Toggle sound effects on/off"""
        self.sfx_enabled = not self.sfx_enabled
        if self.sfx_enabled:
            for sound in self.sfx.values():
                sound.set_volume(self.sfx_volume)
        else:
            for sound in self.sfx.values():
                sound.set_volume(0)