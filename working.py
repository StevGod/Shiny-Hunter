import time
import cv2
import numpy as np
import nxbt
import os
from datetime import datetime

COUNTER_FILE = "encounter_counter.txt"

def save_encounter_image(frame, counter, roi_y, roi_x, quality=50, save_folder="encounters"):
    """Saves a cropped JPEG image of the Pokemon encounter with an encounter counter and timestamp overlay."""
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

def load_counter():
    if os.path.exists(COUNTER_FILE):
        with open(COUNTER_FILE, "r") as f:
            try:
                return int(f.read().strip())
            except ValueError:
                return 0
    return 0

def save_counter(count):
    with open(COUNTER_FILE, "w") as f:
        f.write(str(count))

def setup_video():
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1920)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 1080)

    return cap


def setup_controller(cap):
    nx = nxbt.Nxbt()
    
    controller_index = nx.create_controller(nxbt.PRO_CONTROLLER)
    nx.wait_for_connection(controller_index)

    print("connected")
    time.sleep(1)
    # Goes to first item in home screen
    for _ in range(3):
        nx.press_buttons(controller_index, [nxbt.Buttons.B], 0.1, 0.5)
        print("pressed B")
    nx.press_buttons(controller_index,[nxbt.Buttons.DPAD_UP])
    print("pressed DPAD_UP")
    for x in range(2):
        nx.press_buttons(controller_index, [nxbt.Buttons.DPAD_LEFT])
        print("pressed DPAD_LEFT")

    return nx, controller_index

def soft_reset(nx, ci):
    now = datetime.now()
    current_time = now.strftime("%H:%M:%S")
    
    nx.press_buttons(ci, [nxbt.Buttons.HOME], 0.075, 1.2)
    nx.press_buttons(ci, [nxbt.Buttons.X], 0.1, 0.3)
    nx.press_buttons(ci, [nxbt.Buttons.A], 0.1, 0.8)
    print(f"{current_time}: soft reset")
    
def turn_switch_off(nx, ci):
    nx.press_buttons(ci, [nxbt.Buttons.HOME], 0.2, 1.2)
    nx.press_buttons(ci, [nxbt.Buttons.A], 0.1, 0.8)

def detect_screen(frame, template, roi_y, roi_x, threshold=0.7):
    gray_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    h, w = gray_frame.shape

    y_start, y_end = int(h * roi_y[0]), int(h * roi_y[1])
    x_start, x_end = int(w * roi_x[0]), int(w * roi_x[1])

    roi = gray_frame[y_start:y_end, x_start:x_end]
    cropped_template = template[y_start:y_end, x_start:x_end]

    result = cv2.matchTemplate(roi, cropped_template, cv2.TM_CCOEFF_NORMED)
    return np.any(result >= threshold)


def detect_shiny(cap, ui_template, encounter_template, nx, ci):
    timer = None
    shiny_detected = False
    battle_started = False
    encounter = False
    counter = load_counter()

    while cap.isOpened():
        success, frame = cap.read()
        if not success:
            print("Video ended or cannot be read.")
            break

        now = datetime.now()
        current_time = now.strftime("%H:%M:%S")

        encounter_detected = detect_screen(frame, encounter_template, roi_y=(0.75, 1), roi_x=(0, 0.25)) #detects encounter
        battle_ui_detected = detect_screen(frame, ui_template, roi_y=(0.55, 1), roi_x=(0.9, 1)) #detects battle
        #cv2.putText(frame, str(counter), (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 1, (255,255,255), 2)

        if not encounter and timer is None:
            nx.press_buttons(ci, [nxbt.Buttons.A], 0.1, 1)

        if encounter_detected:
            print(f"{current_time}: Encounter started")
            timer = time.time()
            battle_started = False
            encounter = True

        if not battle_started and battle_ui_detected:
            if not timer is None:
                encounter_duration = time.time() - timer
            counter += 1
            save_counter(counter)
            print(f"{current_time}: Battle started! Encounter {counter} lasted {encounter_duration:.2f} seconds")
            battle_started = True
            if encounter_duration > 4.75 and not shiny_detected:
                print("SHINY!!!")
                save_encounter_image(frame, counter, roi_y=(0.3,0.8),roi_x=(0.6,0.9))
                shiny_detected = True
                turn_switch_off(nx, ci)
                break
                
            soft_reset(nx,ci)
            encounter = False
            battle_started = False
            timer = None

        try:
            cv2.imshow("Shiny Hunt", frame)
        except Exception as e:
            print(f"OpenCV error: {e}")

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
            
        if nx == None or ci == None:
            print("controller disconnected")
            ci = nx.create_controller(
            nxbt.PRO_CONTROLLER,
            reconnect_address=nx.get_switch_addresses())


def main():
    ui_template = cv2.imread("templates/battle_ui_template.png", cv2.IMREAD_GRAYSCALE)
    encounter_template = cv2.imread("templates/encounter_ui_template.png", cv2.IMREAD_GRAYSCALE)

    if ui_template is None or encounter_template is None:
        print("Error loading template images.")
        return

    cap = setup_video()
    nx, ci = setup_controller(cap)

    detect_shiny(cap, ui_template, encounter_template, nx, ci)

    print("disconnected")
    nx.remove_controller(ci)
    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
