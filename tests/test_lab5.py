"""Run the Lab 5 callbacks with synthetic data and no MQTT or GPIO access."""
from datetime import timezone
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch
import json
import os
import runpy
import sys
import unittest

LAB = Path(__file__).resolve().parents[1] / "LABS" / "LAB5"
STAMP = "2026-01-02 03:04:05"


class CheckInTests(unittest.TestCase):
    def setUp(self):
        mqtt = Mock()
        mqtt.Client.side_effect = lambda **kwargs: Mock()
        modules = {"paho": SimpleNamespace(mqtt=SimpleNamespace(client=mqtt)),
                   "paho.mqtt": SimpleNamespace(client=mqtt), "paho.mqtt.client": mqtt,
                   "pytz": Mock(timezone=lambda zone: timezone.utc), "MFRC522_IOT": Mock()}
        with patch.dict(sys.modules, modules), patch.object(sys, "path", [str(LAB), *sys.path]):
            self.pc = runpy.run_path(str(LAB / "Lab5_PC.py"))["Counter"]()
            self.pi = runpy.run_path(str(LAB / "Lab5_PI.py"))["Clock"](1)

    def test_required_settings(self):
        for demo in (self.pc, self.pi):
            for settings in ({}, {"LAB5_BROKER": "127.0.0.1", "LAB5_PORT": "0"},
                             {"LAB5_BROKER": "127.0.0.1", "LAB5_PORT": "65536"},
                             {"LAB5_BROKER": "127.0.0.1", "LAB5_PORT": "bad"}):
                with patch.dict(os.environ, settings, clear=True), self.assertRaises(ValueError):
                    demo.start_tracking()
            demo.client.connect.assert_not_called()

    def test_remote_tls(self):
        with patch.dict(os.environ, {"LAB5_BROKER": "lab.invalid"}, clear=True):
            self.pc.start_tracking()
        self.pc.client.tls_set.assert_called_once_with()
        self.pc.client.connect.assert_called_once_with("lab.invalid", port=8883, keepalive=60)

    def test_scan_and_receipt(self):
        self.pi.reader.read.side_effect = [(1, " "), (2, "bad#field"), (3, " Alex "), KeyboardInterrupt]
        with patch.dict(os.environ, {"LAB5_BROKER": "127.0.0.1"}, clear=True), \
                patch("time.sleep"), self.assertRaises(KeyboardInterrupt):
            self.pi.start_tracking()
        self.pi.client.connect.assert_called_once_with("127.0.0.1", port=1883, keepalive=60)
        self.pi.client.publish.assert_called_once()
        scan = self.pi.client.publish.call_args
        self.assertEqual(scan.args[0], "ANDRE/MFRC")
        self.pc.client.on_message(self.pc.client, None, SimpleNamespace(
            topic=scan.args[0], payload=scan.kwargs["payload"].encode()))
        self.assertIn("Alex", self.pc.records["1"])
        reply = self.pc.client.publish.call_args
        self.assertEqual(reply.args[0], "ANDRE/UID")
        self.assertFalse(reply.kwargs["retain"])
        self.pi.client.on_message(self.pi.client, None, SimpleNamespace(
            topic=reply.args[0], payload=reply.kwargs["payload"].encode()))
        self.assertRegex(self.pi.records["Alex"], r"^[a-f0-9]{32}$")

    def test_reject_invalid_messages(self):
        for demo, topic in ((self.pc, "ANDRE/MFRC"), (self.pi, "ANDRE/UID")):
            for payload in (b"\xff", b"", b"a#b", b"a#b#c#d", b"1#Alex#bad", b"x"*513,
                            ("1##"+STAMP).encode(), ("1#A\nB#"+STAMP).encode(),
                            ("1#"+"a"*65+"#"+STAMP).encode(), b"2#Alex#"+b"a"*32):
                demo.client.on_message(demo.client, None, SimpleNamespace(topic=topic, payload=payload))
            self.assertEqual(demo.records, {})
            demo.client.publish.assert_not_called()

    def test_subscriptions(self):
        for demo, topic in ((self.pc, "ANDRE/MFRC"), (self.pi, "ANDRE/UID")):
            demo.client._host, demo.client._port = "127.0.0.1", 1883
            demo.client.on_connect(demo.client, None, {}, 0)
            demo.client.subscribe.assert_called_once_with(topic, qos=0)

    def test_flow_contract(self):
        nodes = json.loads((LAB / "flows.json").read_text())
        self.assertEqual([n["broker"] for n in nodes if n["type"] == "mqtt-broker"], ["127.0.0.1"])
        self.assertEqual({n["topic"] for n in nodes if n["type"] == "mqtt in"},
                         {"ANDRE/UID", "ANDRE/MFRC"})
        page = next(n["template"] for n in nodes if n.get("format") == "html")
        self.assertNotIn("innerHTML", page)
        self.assertIn("row.cells[1].textContent = name", page)
