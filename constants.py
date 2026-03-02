# Screen settings
SCREEN_WIDTH = 1920
SCREEN_HEIGHT = 1080
FPS = 60
TILE_SIZE = 48  # Scaled up for bigger resolution

# Colors
BACKGROUND = (227, 242, 253)
WALL_COLOR = (96, 125, 139)
FLOOR_COLOR = (240, 248, 255)
PLAYER_CUBE = (77, 210, 255)
COLD_VENT = (0, 188, 212)
HEAT_SOURCE = (255, 87, 34)
EXIT_COLOR = (76, 175, 80)

# Player forms
FORM_CUBE = "cube"
FORM_SNOWMAN = "snowman"
FORM_ICICLE = "icicle"
FORM_PUDDLE = "puddle"

# Form properties
FORM_PROPERTIES = {
    FORM_CUBE: {"speed": 4.5, "size": 30, "temp_drain": 0.1, "color": (77, 210, 255)},
    FORM_SNOWMAN: {"speed": 1.5, "size": 42, "temp_drain": 0.02, "color": (255, 255, 255)},
    FORM_ICICLE: {"speed": 0.75, "size": 18, "temp_drain": 0.03, "color": (179, 229, 252)},
    FORM_PUDDLE: {"speed": 2.25, "size": 36, "temp_drain": 0.3, "color": (128, 216, 255)}
}

# Temperature settings
MAX_TEMP = 100
COLD_VENT_HEAL_RATE = 0.5
HEAT_DAMAGE_RATE = 0.3
COLD_VENT_RANGE = 60
HEAT_SOURCE_RANGE = 120

# Enemy settings
ENEMY_VISION_RANGE = 225
ENEMY_VISION_CONE = 60
ENEMY_PATROL_SPEED = 1.5