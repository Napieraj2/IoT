"""Compare text and byte reads without writing to the tag."""
import time

import RPi.GPIO as GPIO
from MFRC522_IOT import MFRC522_IOT

reader = MFRC522_IOT()

try:
    while True:
        print("Place your tag for reading")
        text_id, text = reader.read()
        print("Place the same tag for reading again")
        byte_id, textbytes = reader.readbytes()
        if text_id == byte_id:
            print("id  :", text_id)
            print("text:", text)
            print("byte:", textbytes)
        else:
            print("Different tags detected. Please retry.")
        time.sleep(1.0)
except KeyboardInterrupt:
    pass
finally:
    GPIO.cleanup()
