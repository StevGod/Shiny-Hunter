import cv2
from config import VIDEO_WIDTH, VIDEO_HEIGHT

def setup_video():
    """Initializes the video capture."""
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, VIDEO_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, VIDEO_HEIGHT)
    return cap
