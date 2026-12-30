"""Game settings, colours, and level difficulty configuration."""

# Window dimensions (pixels), frame rate, and starting player lives
WIDTH, HEIGHT = 800, 600
FPS = 60
START_LIVES = 5

# Colour palette in (Red, Green, Blue) format
BG     = (10, 10, 28)
WHITE  = (255, 255, 255)
GRAY   = (150, 150, 170)
RED    = (230, 70, 70)
GREEN  = (80, 220, 120)
BLUE   = (80, 170, 255)
YELLOW = (255, 220, 70)
ORANGE = (255, 150, 50)
PURPLE = (180, 100, 235)

# Configuration for all 5 levels:
# - name:   Title shown on the level intro banner
# - kills:  Enemies required to clear the level (0 on the boss level)
# - speed:  Downward movement speed of enemies (pixels per frame)
# - delay:  Frames to wait between enemy spawns (60 frames = 1 second)
# - shoot:  Whether enemies can fire bullets back at the player
# - zigzag: Whether enemies weave side-to-side while descending
# - boss:   Whether this level features the Mothership Boss
LEVELS = {
    1: {"name": "Space Patrol",    "kills": 10, "speed": 2, "delay": 70,  "shoot": True, "zigzag": False, "boss": False},
    2: {"name": "Meteor Rush",     "kills": 15,  "speed": 3.5, "delay": 50,  "shoot": True, "zigzag": False, "boss": False},
    3: {"name": "Enemy Fire",      "kills": 18, "speed": 2.8, "delay": 55,  "shoot": True,  "zigzag": False, "boss": False},
    4: {"name": "Zigzag Squad",    "kills": 20, "speed": 3.0, "delay": 55,  "shoot": True,  "zigzag": True,  "boss": False},
    5: {"name": "Galactic Conquest", "kills": 25, "speed": 3.2, "delay": 45,  "shoot": True,  "zigzag": True,  "boss": False},
    6: {"name": "Mothership Boss", "kills": 10,  "speed": 1.8, "delay": 120, "shoot": True,  "zigzag": False, "boss": True},
}
