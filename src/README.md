# src/

**REWRITE.** The original transmitter and receiver scripts were lost with a Raspberry Pi borrowed from the college (finding FN12). Everything here is new code written in December 2026 from the design in the report and paper.

| File | Block | Does | Tested |
|---|---|---|---|
| `manchester.py` | B1, B6 | Text ↔ framed bits ↔ Manchester half-bits | Yes, `tests/` |
| `transmitter.py` | B1 | Frame + encode, then drive GPIO 17 with busy-wait timing | Encoding yes; GPIO not yet on a Pi |
| `receiver.py` | B6 | Sample GPIO 27, resync on the start byte, decode, print | Decoding yes; GPIO not yet on a Pi |
| `channel_sim.py` | B2-B5 | Simulated LEDs, light path, photodiode, LM358 (assumed parameters) | Through `tests/` |
| `link.py` | all | Whole link in one process, writes the flow log | Yes |
| `sweep.py` | — | Simulated range sweep and graph | — |
| `flowlog.py` | — | Flow log writer, from the dossier template | — |
