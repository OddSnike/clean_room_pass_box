# CleanroomPassBox

*CleanroomPassBox* is a benchtop cleanroom pass-box control system (~50 cm transfer chamber) built on a Raspberry Pi that manages the sterile transfer of a sample tray (e.g., vials, test tubes, or semiconductor wafers) between an external laboratory bench and a sterile cleanroom using an ultrasonic distance sensor and two interlocked motorized doors (Door A and Door B).

To track the sample tray along the sealed chamber without perforating the sterile walls and without either door obstructing the ultrasonic beam, the pass-box uses **external magnetic coupling**:

- The sample tray slides inside the enclosed transfer chamber between **Door A** and **Door B**.
- Outside the chamber wall, a **magnetic slider** runs along an unobstructed parallel guide rail, magnetically coupled 1:1 to the internal sample tray and is **NOT CONTROLLED BY THE RASPBERRY PI**.
- The **HC-SR04 ultrasonic sensor** is mounted at the loading end of this external guide rail and measures the distance to the magnetic slider with a completely clear line of sight along the entire travel range (from `2.0` cm to over `40.0` cm).

The system includes the following sensors and actuators:

- An **ultrasonic distance sensor** (HC-SR04), mounted on the external parallel guide rail to measure the position of the magnetically coupled slider (and thus the sample tray) along the pass-box (with a `2.2k` ohm and `3.3k` ohm voltage divider on the `ECHO` pin).
- A first **servo motor** (SG90), used to open and close Door A (entry of the machine).
- A second **servo motor** (SG90), used to open and close Door B (exit of the machine).

To prevent air contamination inside the sterile cleanroom, **Door A and Door B must NEVER be open at the same time**.

All components are connected to the Raspberry Pi through GPIO pins. The GPIO numbering is already configured in BOARD mode (i.e., GPIO pins are referred to by their physical number on the board).

---

## Hardware Wiring Summary (BOARD Mode)

| Component                 | Pin Function           | RPi Physical Pin (BOARD)   | Electrical Notes                                       |
|:--------------------------|:-----------------------|:--------------------------:|:-------------------------------------------------------|
| **Ultrasonic Sensor**     | `VCC` / `GND`          | Pin 2 (5V) / Pin 6 (`GND`) | Requires 5 V supply                                    |
| **Ultrasonic Sensor**     | `TRIG`                 | **Pin 7** (`GPIO 4`)       | 10 us trigger pulse (`0.00001` s)                      |
| **Ultrasonic Sensor**     | `ECHO` (via Divider)   | **Pin 11** (`GPIO 17`)     | Use 2.2k ohm and 3.3k ohm voltage divider (5V to 3.0V) |
| **Servo A ( Entry Door)** | Orange (`PWM Signal`)  | **Pin 12** (`GPIO 18`)     | Red to Pin 4 (5V), Brown to Pin 9 (`GND`)              |
| **Servo B ( Exit Door)**  | Orange (`PWM Signal`)  | **Pin 15** (`GPIO 22`)     | Red to Pin 4 (5V), Brown to Pin 14 (`GND`)             |

---

## Instructions for You

- You are asked to develop *CleanroomPassBox*.
- You **CANNOT** change the signatures of the provided methods, move the provided methods to other classes, or change the names of the provided classes and instance variables. However, you **CAN** add fields, helper methods, or classes, as long as you comply with the provided API.
- The *CleanroomPassBox* requirements are divided into a set of **USER STORIES**, which serve as a to-do list.
- You should be able to develop *CleanroomPassBox* incrementally, without having to understand all the user stories upfront. **DO NOT read ahead.** Instead, **address the user stories one at a time, following the order in which they are provided.** Start by implementing the requirements of the first user story. Once a story has been **IMPLEMENTED**, move on to the **NEXT** one. Naturally, all tests for **previously implemented stories** must continue to **pass as well**.
- Whenever a user story requires you to handle an error situation or safety interlock violation, raise a `CleanroomPassBoxError` exception.

## API Usage

Take a few minutes to understand, at a high level, how the API works (`CleanroomPassBox`, `CleanroomPassBoxError`, and `mock.GPIO` / `RPi.GPIO`). If you do not fully understand the API, do not worry: further details will be provided in the individual user stories.

---

## User Stories

### User Story #1 – Measure the Sample Tray's Position Along the Pass-Box

*CleanroomPassBox* relies on an **ultrasonic distance sensor (HC-SR04)** mounted at the loading end of the external parallel guide rail to measure the position (in centimeters) of the external magnetic slider, which tracks the internal sample tray 1:1 along the ~50 cm pass-box chamber without any door ever obstructing the ultrasonic beam.

The ultrasonic sensor is connected to the Raspberry Pi using two GPIO pins in BOARD mode:

- **BOARD pin 7** (`CleanroomPassBox.TRIG_PIN`): digital output pin used to trigger an ultrasonic burst.
- **BOARD pin 11** (`CleanroomPassBox.ECHO_PIN`): digital input pin (connected through a `2.2k` ohm / `3.3k` ohm voltage divider) used to measure the duration of the reflected echo pulse.

Both pins have **already** been configured in the `CleanroomPassBox` constructor (`TRIG_PIN` as `GPIO.OUT` initialized to `GPIO.LOW`, and `ECHO_PIN` as `GPIO.IN`).

To handle the low-level ultrasonic trigger/echo timing (including the `60` ms settling delay, `10` µs trigger pulse, and `0.05` s watchdog timeout), the helper method `CleanroomPassBox.read_echo_duration() -> float` is **already** provided:

- It returns the measured echo pulse duration `pulse_duration` in seconds (`float`).
- If the sensor times out on either the rising or falling edge, it raises a `TimeoutError`.

**Time-of-Flight Conversion & Range Validation**

Using the speed of sound in air (`34300.0` cm/s) and dividing by `2.0` for the round trip, calculate the tray position rounded to `2` decimal places:

```
dist = round((pulse_duration * 34300.0) / 2.0, 2)
```

The HC-SR04 sensor provides valid physical measurements only in the inclusive range from `2.0` cm to `400.0` cm (`2.0 <= dist <= 400.0`).

**Requirements**

- Implement `CleanroomPassBox.measure_tray_position() -> float` to measure and return the sample tray's position (via the external magnetic slider) in centimeters:
  - Call `self.read_echo_duration()` to obtain `pulse_duration`. If it raises a `TimeoutError`, raise a `CleanroomPassBoxError`.
  - Calculate `dist` using the Time-of-Flight formula above.
  - Check that `dist` is within the inclusive range `2.0` to `400.0` cm. If `dist < 2.0` or `dist > 400.0`, raise a `CleanroomPassBoxError`.
  - Return `dist` as a `float`.

---

### User Story #2 – Control  Door A with Safety Interlock

 Door A (connecting the external laboratory bench to the pass-box chamber) is driven by a first **SG90 servo motor**.

The servo motor is connected to the Raspberry Pi using **BOARD pin 12** (`CleanroomPassBox.SERVO_A_PIN`). It has **already** been configured and started in the `CleanroomPassBox` constructor (`self.servo_a = GPIO.PWM(self.SERVO_A_PIN, 50)`, started at `0.0%` duty cycle), and the helper method `CleanroomPassBox.change_servo_a(duty_cycle: float) -> None` is **already** provided to apply the PWM duty cycle and eliminate servo jitter after settling.

To keep track of  Door A's status (open or closed), use the boolean instance variable `CleanroomPassBox.door_a_open` (already initialized to `False` in the constructor).

**SG90 Servo Motor Specifications ( Door A)**

- Operates at a PWM frequency of `50` Hz (period = `20` ms).
- Door positions and corresponding angles:
  - `open_state = False` (Door A closed): `angle = 0.0` degrees (`duty_cycle = 2.0%`).
  - `open_state = True` (Door A open): `angle = 90.0` degrees (`duty_cycle = 7.0%`).
- The duty cycle corresponding to a target `angle` is calculated using:

```
duty_cycle = (angle / 18.0) + 2.0
```

**Safety Interlock Rule**

 Door A can **NEVER** be opened (`open_state = True`) while Door B is open (`CleanroomPassBox.door_b_open == True`).

**Requirements**

- Implement `CleanroomPassBox.set_door_a(open_state: bool) -> None` to open or close  Door A:
  - Check that `open_state` is a boolean (`isinstance(open_state, bool)`). If it is not a `bool`, raise a `CleanroomPassBoxError`.
  - If `open_state` is `True` and `CleanroomPassBox.door_b_open` is `True`, do **NOT** move the servo motor, leave `CleanroomPassBox.door_a_open` unchanged, and raise a `CleanroomPassBoxError`.
  - Calculate the target `angle` (`90.0` if `open_state` is `True`, `0.0` if `False`) and the corresponding `duty_cycle` using the formula above.
  - Actuate the servo motor by calling `self.change_servo_a(duty_cycle)`.
  - Update `CleanroomPassBox.door_a_open` to `open_state`.

---

### User Story #3 – Control Door B with Safety Interlock

 Door B (connecting the pass-box chamber to the sterile cleanroom) is driven by a second **SG90 servo motor**.

The servo motor is connected to the Raspberry Pi using **BOARD pin 15** (`CleanroomPassBox.SERVO_B_PIN`). It has **already** been configured and started in the `CleanroomPassBox` constructor (`self.servo_b = GPIO.PWM(self.SERVO_B_PIN, 50)`, started at `0.0%` duty cycle), and the helper method `CleanroomPassBox.change_servo_b(duty_cycle: float) -> None` is **already** provided.

To keep track of Door B's status (open or closed), use the boolean instance variable `CleanroomPassBox.door_b_open` (already initialized to `False` in the constructor).

**SG90 Servo Motor Specifications ( Door B)**

- Operates at a PWM frequency of `50` Hz (period = `20` ms).
- Door positions and corresponding angles:
  - `open_state = False` (Door B closed): `angle = 0.0` degrees (`duty_cycle = 2.0%`).
  - `open_state = True` (Door B open): `angle = 90.0` degrees (`duty_cycle = 7.0%`).
- Uses the same duty cycle formula: `duty_cycle = (angle / 18.0) + 2.0`.

**Safety Interlock Rule**

 Door B can **NEVER** be opened (`open_state = True`) while  Door A is open (`CleanroomPassBox.door_a_open == True`).

**Requirements**

- Implement `CleanroomPassBox.set_door_b(open_state: bool) -> None` to open or close Door B:
  - Check that `open_state` is a boolean (`isinstance(open_state, bool)`). If it is not a `bool`, raise a `CleanroomPassBoxError`.
  - If `open_state` is `True` and `CleanroomPassBox.door_a_open` is `True`, do **NOT** move the servo motor, leave `CleanroomPassBox.door_b_open` unchanged, and raise a `CleanroomPassBoxError`.
  - Calculate the target `angle` (`90.0` if `open_state` is `True`, `0.0` if `False`) and the corresponding `duty_cycle`.
  - Actuate the servo motor by calling `self.change_servo_b(duty_cycle)`.
  - Update `CleanroomPassBox.door_b_open` to `open_state`.

---

### User Story #4 – Automatically Manage the Pass-Box Doors by Tray Zone

The pass-box automatically coordinates  Door A and Door B according to the sample tray's position `dist` (measured via the external magnetic slider along the parallel guide rail).

The system reads the tray's position (see User Story #1) and controls  Door A (see User Story #2) and Door B (see User Story #3).

**Pass-Box Zone Rules**

To guarantee that the safety interlock is never violated during zone transitions, **always close the door that must be closed before opening the door that must be opened**:

- **Entry Zone (`2.0 <= dist < 10.0` cm):** The magnetic slider is in the external loading zone; the sample tray is ready to enter the pass-box. Close Door B first (`self.set_door_b(False)`), then open  Door A (`self.set_door_a(True)`).
- **Chamber Purge Zone (`10.0 <= dist <= 25.0` cm):** The sample tray is centered inside the sealed pass-box chamber for decontamination (laminar airflow / UV cycle). Close both doors (`self.set_door_a(False)` and `self.set_door_b(False)`).
- **Exit Zone (`25.0 < dist <= 40.0` cm):** The sample tray has advanced to the sterile side for retrieval inside the cleanroom. Close  Door A first (`self.set_door_a(False)`), then open Door B (`self.set_door_b(True)`).
- **Clear / Idle Zone (`dist > 40.0` cm):** The magnetic slider has reached the end-of-travel parking zone (beyond `40.0` cm) after tray unloading. Close any door that is currently open (i.e., if `self.door_a_open` is `True`, call `self.set_door_a(False)`; if `self.door_b_open` is `True`, call `self.set_door_b(False)`).

**Requirements**

- Implement `CleanroomPassBox.manage_pass_box() -> None` to automatically control both pass-box doors based on the sample tray's measured position:
  - Retrieve the tray's position by calling `CleanroomPassBox.measure_tray_position() -> float`.
  - If `CleanroomPassBox.measure_tray_position()` raises a `CleanroomPassBoxError` (timeout or out-of-range reading), do **NOT** catch it: let it propagate to the caller, leaving the doors in their current state.
  - Actuate  Door A and Door B in the safe order specified by the pass-box zone rules above.
