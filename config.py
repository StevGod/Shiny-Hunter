# Configuration file for color detection and UI interaction

# BGR Colors (for OpenCV)
ENCOUNTER_TOP_POSITIONS = [(int(1280 * 0.3), int(720 * 0.1)), (int(1280 * 0.7), int(720 * 0.1))]
ENCOUNTER_BOTTOM_POSITIONS = [(int(1280 * 0.3), int(720 * 0.9)), (int(1280 * 0.7), int(720 * 0.9))]
ENCOUNTER_BOTTOM_REFERENCE = (41, 41, 41)  # Dark gray

BATTLE_TOP_POSITIONS = [(1000, 150)]
BATTLE_BOTTOM_POSITIONS = [(1200, 700)]
BATTLE_TOP_REFERENCE = (88, 40, 73)  # HP Bar region
BATTLE_BOTTOM_REFERENCE = (143, 138, 80)  # Fight menu region
    

# Threshold for pixel color matching
THRESHOLD = 7

# File paths
COUNTER_FILE = "encounter_counter.txt"

# Video settings
FRAME_SKIP = 1  # Process every nth frame
VIDEO_WIDTH = 1920
VIDEO_HEIGHT = 1080
