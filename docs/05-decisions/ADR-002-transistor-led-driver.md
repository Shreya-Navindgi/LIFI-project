# ADR-002 Drive three LEDs through a 2N2222A transistor

**Status:** Accepted (as built; reconstructed from the report, 2026-12-09)
**Blocks:** B2

## Context
More light at the photodiode means more range and a cleaner signal. But a Raspberry Pi GPIO pin should supply only a few milliamps (16 mA at most per pin), not enough for several LEDs, and loading it heavily slows its edges.

## Options
| Option | For | Against |
|---|---|---|
| A. One LED straight from GPIO 17 | No extra parts | Dim; limited range |
| B. Three LEDs switched by a 2N2222A (as built) | GPIO only supplies about 2.6 mA of base current; LED current comes from the 5 V rail | One shared 220 Ω resistor makes the parallel LEDs share current unevenly (FN13) |
| C. A MOSFET or LED driver IC | Faster switching, more current | More cost and parts than a mini project needed |

## Decision
B: a low-side NPN switch, 1 kΩ base resistor, three white 5 mm LEDs in parallel, 220 Ω to +5 V.

## Consequences
- LED brightness no longer depends on the GPIO pin.
- About 8 mA total through the 220 Ω resistor, shared by three LEDs, is modest: range could improve with one resistor per LED and more current.
