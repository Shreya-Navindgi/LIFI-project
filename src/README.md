# src/

The original transmitter and receiver scripts are on the team's Raspberry Pi and not in any repository yet (finding FN12). [docs/06-run-and-test.md](../docs/06-run-and-test.md) explains how to copy them here.

Expected files:

| File | Block | Does |
|---|---|---|
| `transmitter.py` | B1 | Text → 8-bit ASCII → Manchester half-bits → GPIO 17 |
| `receiver.py` | B6 | GPIO 27 → Manchester pairs → bits → text on the terminal |
| `flowlog.py` | — | From the dossier template: writes the flow log once the scripts call it |
