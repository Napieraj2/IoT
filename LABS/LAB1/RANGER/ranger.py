#!/usr/bin/env python3
import RPi.GPIO as GPIO
import time
import sys
from HCSR04_lib import HCSR04


#GPIO Mode (BOARD / BCM)
GPIO.setwarnings(False)
GPIO.setmode(GPIO.BCM)

TRIG = 4
ECHO = 17

instance = HCSR04(TRIG_pin=TRIG, ECHO_pin=ECHO)  # BCM17

CLEAR_SCREEN = "\033[2J\033[H"
# keep a short pause between measurements to reduce sensor noise
REFRESH_DELAY = 0.1

try:
    instance.init_HCSR04()
    while True:
        try:
            status = "distance is: {:.1f} cm".format(instance.measure_distance())
        except TimeoutError:
            status = "No echo received. Retrying..."
        sys.stdout.write(CLEAR_SCREEN + status + "\n")
        sys.stdout.flush()
        time.sleep(REFRESH_DELAY)
except KeyboardInterrupt:
    pass
finally:
    GPIO.cleanup()
