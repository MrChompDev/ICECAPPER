import numpy as np
import wave
import struct

class MusicGenerator:
    def __init__(self, sample_rate=44100):
        self.sample_rate = sample_rate
        
    def generate_tone(self, frequency, duration, volume=0.3, wave_type='sine'):
        """Generate a tone with given frequency and duration"""
        samples = int(self.sample_rate * duration)
        t = np.linspace(0, duration, samples)
        
        if wave_type == 'sine':
            wave_data = np.sin(2 * np.pi * frequency * t)
        elif wave_type == 'square':
            wave_data = np.sign(np.sin(2 * np.pi * frequency * t))
        elif wave_type == 'sawtooth':
            wave_data = 2 * (t * frequency - np.floor(t * frequency + 0.5))
        elif wave_type == 'triangle':
            wave_data = 2 * np.abs(2 * (t * frequency - np.floor(t * frequency + 0.5))) - 1
        else:
            wave_data = np.sin(2 * np.pi * frequency * t)
        
        # Apply envelope (ADSR)
        envelope = self.adsr_envelope(samples, 0.05, 0.1, 0.7, 0.2)
        wave_data = wave_data * envelope * volume
        
        return wave_data
    
    def adsr_envelope(self, samples, attack=0.05, decay=0.1, sustain=0.7, release=0.2):
        """Create ADSR envelope"""
        attack_samples = int(samples * attack)
        decay_samples = int(samples * decay)
        release_samples = int(samples * release)
        sustain_samples = samples - attack_samples - decay_samples - release_samples
        
        attack_env = np.linspace(0, 1, attack_samples)
        decay_env = np.linspace(1, sustain, decay_samples)
        sustain_env = np.ones(sustain_samples) * sustain
        release_env = np.linspace(sustain, 0, release_samples)
        
        return np.concatenate([attack_env, decay_env, sustain_env, release_env])
    
    def note_to_frequency(self, note):
        """Convert note name to frequency (e.g., 'C4' -> 261.63 Hz)"""
        notes = {
            'C': 0, 'C#': 1, 'D': 2, 'D#': 3, 'E': 4, 'F': 5,
            'F#': 6, 'G': 7, 'G#': 8, 'A': 9, 'A#': 10, 'B': 11
        }
        
        if len(note) == 2:
            note_name = note[0]
            octave = int(note[1])
        else:
            note_name = note[:2]
            octave = int(note[2])
        
        semitone = notes[note_name]
        frequency = 440 * (2 ** ((semitone - 9 + (octave - 4) * 12) / 12))
        return frequency
    
    def create_melody(self, notes, durations, wave_type='sine'):
        """Create melody from sequence of notes"""
        melody = np.array([])
        for note, duration in zip(notes, durations):
            if note == 'REST':
                tone = np.zeros(int(self.sample_rate * duration))
            else:
                freq = self.note_to_frequency(note)
                tone = self.generate_tone(freq, duration, wave_type=wave_type)
            melody = np.concatenate([melody, tone])
        return melody
    
    def save_wav(self, audio_data, filename):
        """Save audio data as WAV file"""
        audio_data = np.int16(audio_data * 32767)
        
        with wave.open(filename, 'w') as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)
            wav_file.setframerate(self.sample_rate)
            wav_file.writeframes(audio_data.tobytes())
        
        print(f"Saved: {filename}")
    
    def generate_menu_music(self):
        """Generate atmospheric menu music"""
        notes = [
            'C4', 'E4', 'G4', 'E4', 'C4', 'E4', 'G4', 'E4',
            'A3', 'C4', 'E4', 'C4', 'A3', 'C4', 'E4', 'C4',
            'F3', 'A3', 'C4', 'A3', 'F3', 'A3', 'C4', 'A3',
            'G3', 'B3', 'D4', 'B3', 'G3', 'B3', 'D4', 'B3'
        ]
        durations = [0.5] * len(notes)
        
        melody = self.create_melody(notes, durations, 'sine')
        self.save_wav(melody, 'assets/menu_music.wav')
    
    def generate_game_music(self):
        """Generate tense gameplay music"""
        notes = [
            'E3', 'REST', 'E3', 'REST', 'E3', 'G3', 'E3', 'D3',
            'C3', 'REST', 'C3', 'REST', 'C3', 'E3', 'D3', 'C3',
            'D3', 'REST', 'D3', 'REST', 'D3', 'F3', 'E3', 'D3',
            'E3', 'REST', 'E3', 'REST', 'G3', 'A3', 'G3', 'E3'
        ]
        durations = [0.3] * len(notes)
        
        melody = self.create_melody(notes, durations, 'square')
        self.save_wav(melody, 'assets/game_music.wav')
    
    def generate_sfx(self):
        """Generate all sound effects"""
        # Form change sound
        notes = ['C5', 'E5', 'G5']
        durations = [0.05, 0.05, 0.1]
        sfx = self.create_melody(notes, durations, 'sine')
        self.save_wav(sfx, 'assets/form_change.wav')
        
        # Detection alert
        notes = ['C6', 'C6', 'C6']
        durations = [0.1, 0.1, 0.15]
        sfx = self.create_melody(notes, durations, 'square')
        self.save_wav(sfx, 'assets/detected.wav')
        
        # Level complete
        notes = ['C4', 'E4', 'G4', 'C5']
        durations = [0.15, 0.15, 0.15, 0.3]
        sfx = self.create_melody(notes, durations, 'sine')
        self.save_wav(sfx, 'assets/level_complete.wav')
        
        # Footstep
        freq = 100
        duration = 0.05
        sfx = self.generate_tone(freq, duration, 0.2, 'square')
        self.save_wav(sfx, 'assets/footstep.wav')
        
        # Cold vent
        notes = ['G5', 'B5', 'D6']
        durations = [0.1, 0.1, 0.2]
        sfx = self.create_melody(notes, durations, 'sine')
        self.save_wav(sfx, 'assets/cold_vent.wav')
        
        # Menu select
        notes = ['C5', 'E5']
        durations = [0.05, 0.1]
        sfx = self.create_melody(notes, durations, 'sine')
        self.save_wav(sfx, 'assets/menu_select.wav')

# Generate all music and SFX
if __name__ == "__main__":
    import os
    if not os.path.exists('assets'):
        os.makedirs('assets')
    
    generator = MusicGenerator()
    print("Generating music and sound effects...")
    generator.generate_menu_music()
    generator.generate_game_music()
    generator.generate_sfx()
    print("Complete! All audio files saved to 'assets/' folder")