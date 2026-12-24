import cv2
import time
import nxbt
import config as CONFIG
from datetime import datetime
from video_capture import setup_video
from controller import setup_controller, soft_reset, ensure_connection
from colour_detection import detect_colour
from utils import load_counter, save_counter, save_encounter_image

def detect_shiny(cap, nx, ci, debug=True):
    timer = None
    encounter = False
    battle_started = False
    shiny_detected = False
    counter = load_counter()

    frame_count = 0

    print(cap)
    while cap.isOpened():
        success, frame = cap.read()
        if not success:
            print("Video ended or cannot be read.")
            break
            
        now = datetime.now()
        current_time = now.strftime("%H:%M:%S")    
            
        encounter_detected = detect_colour(frame, CONFIG.ENCOUNTER_TOP_POSITIONS, CONFIG.ENCOUNTER_BOTTOM_REFERENCE, CONFIG.ENCOUNTER_BOTTOM_POSITIONS, CONFIG.ENCOUNTER_BOTTOM_REFERENCE)
        battle_ui_detected = detect_colour(frame, CONFIG.BATTLE_TOP_POSITIONS, CONFIG.BATTLE_TOP_REFERENCE, CONFIG.BATTLE_BOTTOM_POSITIONS, CONFIG.BATTLE_BOTTOM_REFERENCE)

        if not encounter and timer is None:
            nx.press_buttons(ci, [nxbt.Buttons.A], 0.1, 1)

        if encounter_detected:
            print(f"{current_time}: Encounter started!")
            timer = time.time()
            battle_started = False
            encounter = True

        if not battle_started and battle_ui_detected and timer is not None:
            encounter_duration = time.time() - timer
            counter += 1
            save_counter(counter)
            print(f"{current_time}: Battle started! Encounter {counter} lasted {encounter_duration:.2f} seconds")
            battle_started = True

            if encounter_duration > 4.5 and not shiny_detected:
                print("SHINY DETECTED!!!")
                shiny_detected = True
                save_encounter_image(frame, counter, roi_y=(0.3,0.8),roi_x=(0.6,0.9))
                break  # Stop after finding a shiny

            soft_reset(nx, ci)
            encounter = False
            battle_started = False
            timer = None
        
        try:
            cv2.imshow("Shiny Hunt", frame)
        except Exception as e:
            print(f"OpenCV error: {e}")

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

        ci = ensure_connection(nx, ci)

def main():
    cap = setup_video()
    nx, ci = setup_controller()
    detect_shiny(cap, nx, ci)
    print("Shiny hunting session ended.")
    nx.remove_controller(ci)
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
