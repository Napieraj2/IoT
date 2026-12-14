"""Offline checks for the documented Lab 1 entry points."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import runpy
import sys
import unittest
from unittest.mock import Mock, patch

LAB = Path(__file__).resolve().parents[1] / "LABS" / "LAB1"


class LabChecks(unittest.TestCase):
    def setUp(self):
        self.gpio = Mock()
        self.enter_mock(patch.dict(sys.modules, {
            "RPi": Mock(GPIO=self.gpio), "RPi.GPIO": self.gpio,
        }))
        self.clock = Mock()
        sensor = runpy.run_path(str(LAB / "RANGER" / "HCSR04_lib.py"))["HCSR04"]
        self.sensor = sensor(4, 17)
        self.enter_mock(patch.dict(sensor.measure_distance.__globals__, time=self.clock))

    def enter_mock(self, patcher):
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_distance(self):
        self.gpio.input.side_effect = [0, 1, 1, 0]
        self.clock.monotonic.side_effect = [0, .001, .002, .002, .003, .004]
        self.assertAlmostEqual(self.sensor.measure_distance(), 34.3)

    def test_missing_rise_then_retry(self):
        self.gpio.input.side_effect = [0, 1, 0]
        self.clock.monotonic.side_effect = [0, .06, .1, .101, .101, .102]
        with self.assertRaises(TimeoutError):
            self.sensor.measure_distance()
        self.assertAlmostEqual(self.sensor.measure_distance(), 17.15)

    def test_missing_fall(self):
        self.gpio.input.side_effect = [1, 1]
        self.clock.monotonic.side_effect = [0, .001, .001, .06]
        with self.assertRaises(TimeoutError):
            self.sensor.measure_distance()

    def run_demo(self, path):
        script = LAB / path
        output = StringIO()
        with patch.object(sys, "path", [str(script.parent), *sys.path]), redirect_stdout(output):
            runpy.run_path(str(script), run_name="__main__")
        self.gpio.cleanup.assert_called_once()
        return output.getvalue()

    def test_temperature_standalone_import(self):
        self.gpio.setup.side_effect = KeyboardInterrupt
        self.run_demo("TEMP/DHT11.py")
        self.gpio.setup.assert_called_once_with(17, self.gpio.OUT)

    def test_range_demo_recovers(self):
        driver = Mock()
        driver.HCSR04.return_value.measure_distance.side_effect = [TimeoutError, 12.5, KeyboardInterrupt]
        with patch.dict(sys.modules, HCSR04_lib=driver), patch("time.sleep"):
            output = self.run_demo("RANGER/ranger.py")
        self.assertIn("Retrying", output)
        self.assertIn("12.5 cm", output)

    def test_mismatched_tags_are_not_paired(self):
        driver = Mock()
        reader = driver.MFRC522_IOT.return_value
        reader.read.side_effect = [(1, "sample"), KeyboardInterrupt]
        reader.readbytes.return_value = (2, b"other")
        with patch.dict(sys.modules, MFRC522_IOT=driver), patch("time.sleep"):
            output = self.run_demo("RFID/reading_writing.py")
        self.assertIn("Different tags", output)
        self.assertNotIn("Written", output)
        self.assertNotIn("sample", output)
        reader.writebytes.assert_not_called()
