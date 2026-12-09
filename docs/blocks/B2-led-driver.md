# B2 LED driver

**Responsibility (one sentence):** let one GPIO pin switch three white LEDs on and off fast, without drawing their current from the pin.
**Not responsible for:** timing (B1).

## Inputs
| Name | From | Shape / type | Example | Required? |
|---|---|---|---|---|
| GPIO 17 waveform | B1 | K2 | 3.3 V HIGH / 0 V LOW | Yes |

## Outputs
| Name | To | Shape / type | Example |
|---|---|---|---|
| Light pulses | B3 | K3 | LEDs on for each HIGH half-bit |

## Steps
1. GPIO 17 HIGH drives base current through the 1 kΩ resistor; the 2N2222A saturates and pulls the LED cathodes to ground, so the three LEDs light. GPIO 17 LOW turns the transistor off and the LEDs go dark.

## Config
| Key | Value | Why this value | Source |
|---|---|---|---|
| Base resistor | 1 kΩ | Limits base current to about (3.3 − 0.7) / 1000 ≈ 2.6 mA, well within the GPIO pin's limit | Report p. 17 |
| Transistor | 2N2222A NPN, emitter to ground, collector to the LED cathodes | A low-side switch; a GPIO pin alone can't supply three LEDs | Report p. 17 |
| LEDs | 3 × white 5 mm, in parallel | More light, so more range and a cleaner signal at the photodiode | Report p. 15, p. 17 |
| Current resistor | 220 Ω from +5 V to the joined anodes | Limits the LED current | Report p. 17 |

## State
None.

## Errors
| Case | What happens now | What should happen | Log event |
|---|---|---|---|
| One shared 220 Ω for three parallel LEDs | The LEDs share current unevenly; the brightest takes most (FN13) | One resistor per LED | none (hardware) |
| LEDs switch too slowly for the half-bit time | Edges smear; decoding errors | Measure rise/fall time with a scope | none (hardware) |

## Log events
| event | when | fields |
|---|---|---|
| `led_driven` | step 1 | `counts.half_bits`, `counts.on_pct` (simulator only: real hardware can't log itself) |

## Code
None: hardware. Circuit photo in report Fig. 1 (p. 16); no schematic exists (FN11). Simulated in `src/channel_sim.py`.

## Open questions
- With a 220 Ω resistor and white LEDs (about 3 V forward drop), the total LED current is about (5 − 3 − 0.2) / 220 ≈ 8 mA, shared by three LEDs. Was that bright enough at 2 m?
