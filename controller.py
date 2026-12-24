import nxbt
import time

def setup_controller():
    """Sets up the virtual controller connection."""
    nx = nxbt.Nxbt()
    controller_index = nx.create_controller(nxbt.PRO_CONTROLLER)
    nx.wait_for_connection(controller_index)
    print("Controller connected.")
    for _ in range(3):
        nx.press_buttons(controller_index, [nxbt.Buttons.B], 0.1, 0.5)
        print("pressed B")
    nx.press_buttons(controller_index,[nxbt.Buttons.DPAD_UP])
    print("pressed DPAD_UP")
    for x in range(2):
        nx.press_buttons(controller_index, [nxbt.Buttons.DPAD_LEFT])
        print("pressed DPAD_LEFT")
    time.sleep(1)
    return nx, controller_index

def soft_reset(nx, ci):
    """Performs a soft reset in the game."""
    nx.press_buttons(ci, [nxbt.Buttons.HOME], 0.05, 0.8)
    nx.press_buttons(ci, [nxbt.Buttons.X], 0.1, 0.3)
    nx.press_buttons(ci, [nxbt.Buttons.A], 0.1, 0.8)
    print("Soft reset triggered.")

def ensure_connection(nx, ci):
    """Re-establishes controller connection if lost."""
    if nx is None or ci is None:
        print("Controller disconnected, attempting to reconnect...")
        ci = nx.create_controller(nxbt.PRO_CONTROLLER, reconnect_address=nx.get_switch_addresses())
    return ci
