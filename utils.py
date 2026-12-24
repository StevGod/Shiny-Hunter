import os
import time
import cv2
from config import COUNTER_FILE

def load_counter():
    """Loads the encounter counter from a file"""
    if os.path.exists(COUNTER_FILE):
        with open(COUNTER_FILE, "r") as f:
            try:
                return int(f.read().strip())
            except ValueError:
                return 0
    return 0

def save_counter(count):
    """Saves the updated counter"""
    with open(COUNTER_FILE, "w") as f:
        f.write(str(count))

def save_encounter_image(frame, counter, roi_y, roi_x, quality=50, save_folder="encounters"):
    """Saves a cropped JPEG image of the Pokemon encounter with an encounter counter and timestamp overlay"""
    if not os.path.exists(save_folder):
        os.makedirs(save_folder)
    
    # Get frame dimensions and crop region of interest (ROI)
    y_start, y_end = int(frame.shape[0] * roi_y[0]), int(frame.shape[0] * roi_y[1])
    x_start, x_end = int(frame.shape[1] * roi_x[0]), int(frame.shape[1] * roi_x[1])
    roi = frame[y_start:y_end, x_start:x_end]
    
    # Add encounter counter and timestamp overlay
    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = 1
    font_color = (255, 255, 255)  # White text
    thickness = 2
    
    encounter_text = f"Encounter: {counter}"
    timestamp_text = time.strftime("%Y-%m-%d %H:%M:%S")
    
    cv2.putText(roi, encounter_text, (10, 30), font, font_scale, font_color, thickness)
    cv2.putText(roi, timestamp_text, (10, 60), font, font_scale, font_color, thickness)
    
    filename = os.path.join(save_folder, f"encounter {counter}.jpg")
    cv2.imwrite(filename, roi, [cv2.IMWRITE_JPEG_QUALITY, quality])
    print(f"Saved encounter: {filename}")
