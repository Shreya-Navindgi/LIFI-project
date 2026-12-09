# src/

The original transmitter and receiver scripts are lost (finding FN12): they were only on a Raspberry Pi borrowed from the college, which has been returned.

A rewrite from the documented design would add:

| File | Block | Does |
|---|---|---|
| `transmitter.py` | B1 | Text → 8-bit ASCII → Manchester half-bits → GPIO 17 |
| `receiver.py` | B6 | GPIO 27 → Manchester pairs → bits → text on the terminal |
| `flowlog.py` | — | From the dossier template: writes the flow log once the scripts call it |
