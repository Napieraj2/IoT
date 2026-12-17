# IoT labs

Start with the lab that matches your hardware. Run the Python checks below on a laptop before connecting a Raspberry Pi.

| Lab | Entry points | What to check |
| --- | --- | --- |
| [1 · Sensors and RFID](LABS/LAB1/README.md) | Range, temperature and tag demos | Confirm GPIO numbering and run one demo at a time. The range and temperature demos both use BCM 17. |
| [2 · Modulation](LABS/LAB2/README.md) | [Flowgraphs](LABS/LAB2/GRC/) and [BER plot](LABS/LAB2/BER_Plots.py) | Edit the GNU Radio graphs at the source. The standalone plot uses recorded arrays. |
| [5 · MQTT check-in](LABS/LAB5/) | [Pi reader](LABS/LAB5/Lab5_PI.py), [desktop counter](LABS/LAB5/Lab5_PC.py) and Node-RED flow | Use synthetic names and tags only. Configure the isolated broker as described below. A check-in message does not establish identity. |
| [6 · Network exercises](LABS/LAB6/) | Socket and cryptography coursework | Keep demonstrations isolated from real traffic and private data. |

## Offline checks

From the repository root, run `python3 -m unittest discover -s tests -v` with Python 3.10 or later. The tests use a simulated GPIO interface and clock. They cover distance conversion, missing echoes, recovery, and temperature demo startup. Run the [Lab 1 checks](LABS/LAB1/README.md) on the Pi to verify real timing and wiring.

## Lab 5 setup

Use paho-mqtt 2.x with its version 1 callbacks. The Pi also needs pytz and the
[RFID dependencies](LABS/LAB1/RFID/requirements.txt). Set LAB5_BROKER explicitly
for both scripts before launch. For a single isolated host use 127.0.0.1
(port 1883), matching the [Node-RED flow](LABS/LAB5/flows.json). For separate
hosts use a private broker hostname with a trusted TLS certificate (port 8883).
LAB5_PORT overrides the port. Configure Node-RED for the same broker and TLS
before enabling it. Keep the dashboard and broker isolated from other users.

Start Lab5_PC.py before Lab5_PI.py. Open /attendence on the Node-RED host.
The scan topic ANDRE/MFRC carries scanner#name#YYYY-MM-DD HH:MM:SS in Eastern
time. ANDRE/UID replies with scanner#name#receipt (32 lowercase hex digits).
Fields must be nonblank, at most 64 characters, without # or control characters.
The table shows the latest scan per name. Use distinct synthetic names.
Receipts arriving before their scan are ignored. A receipt is not proof of identity.

The unittest suite uses fake MQTT clients and a simulated reader. For an optional
browser check with Python Playwright and Chromium installed, run
`python3 tests/check_dashboard.py`. It loads the exported HTML with fake sockets
and intercepts page requests locally. It does not run Node-RED.
