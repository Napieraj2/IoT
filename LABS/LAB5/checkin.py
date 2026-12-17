"""Shared wire format and connection settings for the Lab 5 demos."""
import os
import re

SCAN = "ANDRE/MFRC"
RECEIPT = "ANDRE/UID"


def connect(client):
    host = os.getenv("LAB5_BROKER", "").strip()
    if not host:
        raise ValueError("Set LAB5_BROKER to your isolated lab broker")
    local = host in {"127.0.0.1", "::1"}
    port = int(os.getenv("LAB5_PORT", "1883" if local else "8883"))
    if not 1 <= port <= 65535:
        raise ValueError("LAB5_PORT must be between 1 and 65535")
    if not local:
        client.tls_set()
    client.connect(host, port=port, keepalive=60)


def decode(payload, topic):
    if not isinstance(payload, (bytes, bytearray)) or len(payload) > 512:
        return None
    try:
        parts = payload.decode("utf-8").split("#")
    except UnicodeDecodeError:
        return None
    if len(parts) != 3 or any(not field.strip() or len(field) > 64 or
                              re.search(r"[\x00-\x1f\x7f-\x9f\ufffd]", field)
                              for field in parts):
        return None
    if topic == SCAN and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2}", parts[2]):
        return parts
    if topic == RECEIPT and re.fullmatch(r"[0-9a-f]{32}", parts[2]):
        return parts
    return None
