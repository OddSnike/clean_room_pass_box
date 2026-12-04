"""
Live execution script for the Cleanroom Pass-Box on physical Raspberry Pi hardware.
"""
import time
from math import dist

from cleanroom_pass_box import CleanroomPassBox
from cleanroom_pass_box_error import CleanroomPassBoxError


def main():
    print("=== Cleanroom Pass-Box (Real Hardware Mode) ===")
    print("Ultrasonic (External Rail): TRIG=Pin 7, ECHO=Pin 11 (via 2.2k/3.3k divider) | Servo A: Pin 12 | Servo B: Pin 15")
    print("Press Ctrl+C to stop.\n")

    pass_box = CleanroomPassBox()

    try:
        while True:
            try:
                pass_box.set_door_a(True)
                time.sleep(2)
                pass_box.set_door_a(False)
                time.sleep(2)
            except CleanroomPassBoxError as e:
                print(f"[WARNING] Sensor/Pass-Box fault: {e}")
            time.sleep(0.5)
    except KeyboardInterrupt:
        print("\nClosing pass-box doors and shutting down...")
        pass_box.set_door_a(False)
        pass_box.set_door_b(False)
    finally:
        pass_box.cleanup()


if __name__ == "__main__":
    main()
