"""
Live execution script for the Cleanroom Pass-Box on physical Raspberry Pi hardware.
"""
import time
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
                dist = pass_box.measure_tray_position()
                pass_box.manage_pass_box()
                print(
                    f"[PASS-BOX] Tray Pos: {dist:5.1f} cm | "
                    f"Door A: {'OPEN' if pass_box.door_a_open else 'CLOSED'} | "
                    f"Door B: {'OPEN' if pass_box.door_b_open else 'CLOSED'}"
                )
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
