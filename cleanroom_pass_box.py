import time
try:
    import RPi.GPIO as GPIO
except (ImportError, RuntimeError):
    from mock import GPIO

from cleanroom_pass_box_error import CleanroomPassBoxError


class CleanroomPassBox:
    """
    Benchtop Cleanroom Pass-Box Controller (1 Sensor + 2 Actuators).
    - Sensor 1: HC-SR04 Ultrasonic Sensor on external parallel rail tracking the magnetically
      coupled sample-tray slider (TRIG on Pin 7, ECHO via 2.2k/3.3k divider on Pin 11).
    - Actuator 1: SG90 Servo Motor A on Pin 12 (BOARD mode).
    - Actuator 2: SG90 Servo Motor B on Pin 15 (BOARD mode).
    """

    TRIG_PIN = 7
    ECHO_PIN = 11
    SERVO_A_PIN = 12
    SERVO_B_PIN = 15
    SERVO_SETTLE_DELAY = 0.25
    TIMEOUT = 0.05

    def __init__(self):
        GPIO.setmode(GPIO.BOARD)
        GPIO.setwarnings(False)

        GPIO.setup(self.TRIG_PIN, GPIO.OUT)
        GPIO.setup(self.ECHO_PIN, GPIO.IN)
        GPIO.setup(self.SERVO_A_PIN, GPIO.OUT)
        GPIO.setup(self.SERVO_B_PIN, GPIO.OUT)

        GPIO.output(self.TRIG_PIN, GPIO.LOW)

        self.servo_a = GPIO.PWM(self.SERVO_A_PIN, 50)
        self.servo_b = GPIO.PWM(self.SERVO_B_PIN, 50)
        self.servo_a.start(0.0)
        self.servo_b.start(0.0)

        self.door_a_open = False
        self.door_b_open = False

    def read_echo_duration(self) -> float:
        """
        Low-level helper (already provided): triggers the HC-SR04 sensor (60 ms settle + 10 us pulse)
        and returns the ECHO pulse duration in seconds, raising TimeoutError if TIMEOUT is exceeded.
        """
        GPIO.output(self.TRIG_PIN, GPIO.LOW)
        time.sleep(0.06)
        GPIO.output(self.TRIG_PIN, GPIO.HIGH)
        time.sleep(0.00001)
        GPIO.output(self.TRIG_PIN, GPIO.LOW)
        deadline = time.time() + self.TIMEOUT
        pulse_start = time.time()
        while GPIO.input(self.ECHO_PIN) == GPIO.LOW:
            pulse_start = time.time()
            if pulse_start > deadline:
                raise TimeoutError("Ultrasonic ECHO rising edge timeout")

        pulse_end = time.time()
        while GPIO.input(self.ECHO_PIN) == GPIO.HIGH:
            pulse_end = time.time()
            if pulse_end > deadline:
                raise TimeoutError("Ultrasonic ECHO falling edge timeout")

        return pulse_end - pulse_start

    def measure_tray_position(self) -> float:
        """
        User Story 1: Measures and validates the magnetically coupled sample tray position
        in centimeters [2.0, 400.0] using read_echo_duration().
        """
        try:
            pulse_duration =self.read_echo_duration()
        except:
            raise CleanroomPassBoxError
        dist = round((pulse_duration * 34300.0) / 2.0, 2)
        if 2<=dist<=400:
            return dist
        raise CleanroomPassBoxError

    def change_servo_a(self, duty_cycle: float) -> None:
        self.servo_a.ChangeDutyCycle(duty_cycle)
        time.sleep(self.SERVO_SETTLE_DELAY)
        self.servo_a.ChangeDutyCycle(0.0)

    def change_servo_b(self, duty_cycle: float) -> None:
        self.servo_b.ChangeDutyCycle(duty_cycle)
        time.sleep(self.SERVO_SETTLE_DELAY)
        self.servo_b.ChangeDutyCycle(0.0)

    def set_door_a(self, open_state: bool) -> None:
        """
        User Story 2: Opens/closes Door A while enforcing mutual exclusion with Door B.
        """
        if open_state:
            if self.door_b_open:
                raise CleanroomPassBoxError
            if self.door_a_open:
                return
            self.change_servo_a(7)
            self.door_a_open = True
        else:
            if self.door_a_open:
                self.change_servo_a(2)
                self.door_a_open = False

    def set_door_b(self, open_state: bool) -> None:
        """
        User Story 3: Opens/closes Door B while enforcing mutual exclusion with Door A.
        """
        pass

    def manage_pass_box(self) -> None:
        """
        User Story 4: Manages Door A and Door B sequentially based on sample tray position zones.
        """
        pass

    def cleanup(self) -> None:
        self.servo_a.stop()
        self.servo_b.stop()
        GPIO.cleanup()
