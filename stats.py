import time

class StatsTracker:
    def __init__(self):
        self.level_start_time = 0
        self.total_time = 0
        self.deaths = 0
        self.form_changes = 0
        self.snowmen_collected_total = 0
        self.levels_completed = 0
        self.level_times = []
        
    def start_level(self):
        """Start timing a level"""
        self.level_start_time = time.time()
    
    def complete_level(self):
        """Record level completion time"""
        if self.level_start_time > 0:
            level_time = time.time() - self.level_start_time
            self.level_times.append(level_time)
            self.total_time += level_time
            self.levels_completed += 1
            self.level_start_time = 0
            return level_time
        return 0
    
    def record_death(self):
        """Record a death"""
        self.deaths += 1
    
    def record_form_change(self):
        """Record a form change"""
        self.form_changes += 1
    
    def record_snowman(self):
        """Record snowman collection"""
        self.snowmen_collected_total += 1
    
    def get_current_level_time(self):
        """Get current level elapsed time"""
        if self.level_start_time > 0:
            return time.time() - self.level_start_time
        return 0
    
    def format_time(self, seconds):
        """Format time as MM:SS.ms"""
        minutes = int(seconds // 60)
        secs = int(seconds % 60)
        ms = int((seconds % 1) * 100)
        return f"{minutes:02d}:{secs:02d}.{ms:02d}"
    
    def get_average_time(self):
        """Get average level completion time"""
        if self.levels_completed > 0:
            return self.total_time / self.levels_completed
        return 0
    
    def reset(self):
        """Reset all stats"""
        self.level_start_time = 0
        self.total_time = 0
        self.deaths = 0
        self.form_changes = 0
        self.snowmen_collected_total = 0
        self.levels_completed = 0
        self.level_times = []