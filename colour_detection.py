import cv2
import numpy as np
from config import THRESHOLD

def is_colour_match(colour, reference_colour, tolerance=30):
    """Check if a colour is within the given tolerance of a reference colour."""
    return all(abs(c - r) <= tolerance for c, r in zip(colour, reference_colour))

def detect_colour(frame, top_positions, top_reference, bottom_positions, bottom_reference, tolerance=30):
    """Detects a screen type based on top and bottom pixel colours."""
    # Extract colours from the frame
    top_colours = [frame[y, x] for x, y in top_positions]
    bottom_colours = [frame[y, x] for x, y in bottom_positions]
    
    # Convert from BGR to RGB (OpenCV loads images in BGR format)
    top_colours = [colour[::-1] for colour in top_colours]
    bottom_colours = [colour[::-1] for colour in bottom_colours]
    
    # Check if top colours match their reference
    top_match = all(is_colour_match(colour, top_reference, tolerance) for colour in top_colours)
    bottom_match = all(is_colour_match(colour, bottom_reference, tolerance) for colour in bottom_colours)
    
    return top_match and bottom_match
