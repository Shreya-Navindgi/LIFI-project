# 07 Risks

## Privacy

- **No personal data in the system.** It sends short test messages ("HI", "Hello World") between two circuits on one desk.
- **The team.** Names appear in the README credits and in the report and paper with the team's agreement (2026-12-09). Every email address and university number (USN) in `docs/references/` is blacked out.
- **Secrets.** None.
- **The IEEE paper.** If it is published by an IEEE conference, check its rules before sharing this repo publicly.

## Technical risks

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| GPIO 27 over 3.3 V from a 5 V LM358 (FN4) | Unknown | A damaged Pi input | Power the LM358 from 3.3 V, or divide its output |
| Python `time.sleep` jitter at 0.5 ms half-bits (FN8) | High under load | Bit errors | Busy-wait on `time.perf_counter_ns`, or use hardware PWM / `pigpio` waveforms |
| No start pattern (FN9) | High when the receiver starts late | Whole message garbled | Preamble plus start byte |
| Ambient light and fluorescent flicker | High indoors | False edges | Shield tube, optical filter, comparator with hysteresis |
| Claims without numbers (FN1) | Certain today | Reviewers can't trust "high accuracy" | Measure SC1-SC4 |
| Scripts lost with the borrowed Pi (FN12) | Happened | The project can't be rerun as built | Keep code in a repository from day one; the rewrite is now in this repo |
| The rewrite's GPIO scripts have never run on a Pi | Certain today | Timing or wiring surprises on first run | Run F1 on a Pi with a scope on GPIO 17 and GPIO 27 |
| Simulated numbers taken as measured | Medium | Wrong claims about range | Every simulated graph says "SIMULATED, assumed parameters" |

## Safety

Low voltage (3.3 V and 5 V) only. White LEDs at these currents are safe to look at briefly.
