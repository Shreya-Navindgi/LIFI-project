# B5 LM358 amplifier

**Responsibility (one sentence):** amplify the photodiode's small voltage swing into clean HIGH and LOW levels that GPIO 27 can read.
**Not responsible for:** decoding (B6).

**My part (Shreya):** the receiver circuit.

## Inputs
| Name | From | Shape / type | Example | Required? |
|---|---|---|---|---|
| Analog voltage | B4 | K5 | A few hundred mV swing | Yes |

## Outputs
| Name | To | Shape / type | Example |
|---|---|---|---|
| Logic level | B6 | K6 | HIGH (light) / LOW (dark) on GPIO 27 |

## Steps
1. The LM358, "configured as a voltage amplifier" (paper §IV-C), raises the photodiode voltage so that light reads as HIGH and dark as LOW on GPIO 27.

## Config
| Key | Value | Why this value | Source |
|---|---|---|---|
| Op-amp | LM358 | Cheap, single-supply, common in student kits | Report p. 18; paper §IV-C |
| Gain / resistors | Not stated | — | — |
| Supply | Not stated: 5 V would risk the GPIO pin (FN4) | — | — |

## State
None.

## Errors
| Case | What happens now | What should happen | Log event |
|---|---|---|---|
| LM358 on 5 V drives GPIO 27 above 3.3 V | Its high output can reach about 3.5 V, over the Pi's 3.3 V input limit (FN4) | Run it from 3.3 V, or add a divider or clamp at its output | none (hardware) |
| LM358 too slow at ~1 kbps | Its slew rate (about 0.3 V/µs) is fine here; at much higher rates edges round off | A faster op-amp or comparator for higher rates | `invalid_symbol` (B6) |
| No hysteresis | Edges chatter near the threshold under flicker | Use it as a comparator with hysteresis | `invalid_symbol` (B6) |
| Room light lifts the dark level near the fixed threshold | Simulated: 15 of 80 levels wrong at 20 % room light; message lost (F2, FN14) | AC coupling or an auto-zeroing threshold (F4) | `amp_out`, `invalid_symbol` |

## Log events
| event | when | fields |
|---|---|---|
| `amp_out` | step 1 | `counts.threshold_mv`, `counts.adaptive`, `counts.wrong_levels` (simulator only) |

## Code
None: hardware. Not drawn in the report's block diagram (Fig. 3), which shows a "voltage divider filter circuit" instead (FN3). Simulated in `src/channel_sim.py`, with a fixed threshold (as built) or an adaptive one (`--adaptive`, to-be).

## Open questions
- Was the LM358 used as an amplifier or as a comparator? With what supply?
- Was it in the final demo, or only the divider (report p. 23)?
