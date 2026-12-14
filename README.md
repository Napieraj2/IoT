# IoT labs

Start with the lab that matches your hardware. Run the Python checks below on a laptop before connecting a Raspberry Pi.

| Lab | Entry points | What to check |
| --- | --- | --- |
| [1 · Sensors and RFID](LABS/LAB1/README.md) | Range, temperature and tag demos | Confirm GPIO numbering and run one demo at a time. The range and temperature demos both use BCM 17. |
| [2 · Modulation](LABS/LAB2/README.md) | [Flowgraphs](LABS/LAB2/GRC/) and [BER plot](LABS/LAB2/BER_Plots.py) | Edit the GNU Radio graphs at the source. The standalone plot uses recorded arrays. |
| [5 · MQTT check-in](LABS/LAB5/) | [Pi reader](LABS/LAB5/Lab5_PI.py), [desktop counter](LABS/LAB5/Lab5_PC.py) and Node-RED flow | Use synthetic names and tags only. The sample broker and topics are public. A check-in message does not establish identity. |
| [6 · Network exercises](LABS/LAB6/) | Socket and cryptography coursework | Keep demonstrations isolated from real traffic and private data. |

## Offline checks

From the repository root, run `python3 -m unittest discover -s tests -v` with Python 3.10 or later. The tests use a simulated GPIO interface and clock. They cover distance conversion, missing echoes, recovery, and temperature demo startup. Run the [Lab 1 checks](LABS/LAB1/README.md) on the Pi to verify real timing and wiring.
