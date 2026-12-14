#!/usr/bin/env python3
"""
"THE DIETCOKE LICENSE" (Revision 01):
uone wrote this code. As long as you retain this notice,
you can do whatever you want with this stuff. If we
meet someday, and you think this stuff is worth it, you can
buy me a bottle of diet coke in return.
Since I don't like beer and sugar, I don't use Beerware License.

uone http://homepages.rpi.edu/~wangy52
"""

import RPi.GPIO as GPIO
import time

class HCSR04:

    def __init__(self, TRIG_pin, ECHO_pin):
        self.TRIG_pin = TRIG_pin
        self.ECHO_pin = ECHO_pin
        self.__initialized = False
        self.SOUND_SPEED = 34300 # cm/sec

    def init_HCSR04(self):
        # set Trig port to be output
        # set Echo port to be input
        GPIO.setup(self.TRIG_pin, GPIO.OUT)
        GPIO.setup(self.ECHO_pin, GPIO.IN)

        # set Trig to be low
        GPIO.output(self.TRIG_pin, False)
        time.sleep(0.080) #
        # print("sensor is ready")
        self.__initialized = True

    def _wait_for_level(self, level, timeout):
        deadline = time.monotonic() + timeout
        while GPIO.input(self.ECHO_pin) != level:
            if time.monotonic() >= deadline:
                raise TimeoutError(f"Echo did not reach level {level}")
        return time.monotonic()

    def measure_distance(self, timeout=0.05):
        """Return centimetres or raise TimeoutError after a missing echo edge."""
        if not self.__initialized:
            self.init_HCSR04()

        GPIO.output(self.TRIG_pin, True)
        time.sleep(0.00001)
        GPIO.output(self.TRIG_pin, False)

        pulse_start = self._wait_for_level(1, timeout)
        pulse_end = self._wait_for_level(0, timeout)
        time.sleep(0.080)
        return (pulse_end - pulse_start) * self.SOUND_SPEED / 2
