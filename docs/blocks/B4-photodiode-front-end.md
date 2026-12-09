# B4 Photodiode front end

**Responsibility (one sentence):** turn the light hitting the photodiode into a voltage that rises and falls with the LED pulses.
**Not responsible for:** making clean logic levels (B5).

**My part (Shreya):** the receiver circuit.

## Inputs
| Name | From | Shape / type | Example | Required? |
|---|---|---|---|---|
| Received light | B3 | K4 | Pulses plus ambient light | Yes |

## Outputs
| Name | To | Shape / type | Example |
|---|---|---|---|
| Analog voltage | B5 | K5 | Higher when lit (assumed orientation) |

## Steps
1. The reverse-biased photodiode passes a current proportional to the light; across the 10 kΩ resistor this becomes a voltage at their junction.

## Config
| Key | Value | Why this value | Source |
|---|---|---|---|
| Sensor | Photodiode, reverse-biased | Responds in microseconds; an LDR takes tens of milliseconds ([ADR-003](../05-decisions/ADR-003-photodiode-and-lm358.md)) | Report p. 11, p. 18 |
| Load resistor | 10 kΩ | Sets the gain: bigger gives more volts per microamp but slower edges | Report p. 18; paper §IV-C |
| Supply | Not stated | Matters for B5 and the GPIO limit (FN4) | — |

## State
None.

## Errors
| Case | What happens now | What should happen | Log event |
|---|---|---|---|
| Too little light (distance) | Voltage swing too small; B5 can't tell on from off | More LED current, a lens, or more gain | `no_signal` (B6) |
| Ambient light raises the baseline | Swing rides on a large offset | AC coupling or an adaptive threshold | `invalid_symbol` (B6) |

## Log events
| event | when | fields |
|---|---|---|
| `pd_voltage` | step 1 | `counts.swing_mv`, `counts.baseline_mv`, `counts.min_mv`, `counts.max_mv` (simulator only; on hardware, use a scope) |

## Code
None: hardware. Simulated in `src/channel_sim.py`.

## Open questions
- Was the photodiode on the 3.3 V or the 5 V rail?
