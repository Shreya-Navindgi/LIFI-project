# ADR-003 Receive with a photodiode and an LM358, not an LDR

**Status:** Accepted (as built; reconstructed from the report and paper, 2026-12-09)
**Blocks:** B4, B5

## Context
The receiver must follow light changes every half-bit (about 0.5 ms at 1 kbps). The report cites Arif and Patel, who found photodiodes faster and more sensitive than LDRs (report p. 11). The first version fed the photodiode's voltage divider straight into GPIO 27; the LM358 was added later "for better signal clarity" (report p. 15).

## Options
| Option | For | Against |
|---|---|---|
| A. LDR in a divider | Cheapest; big resistance change | Responds in tens of milliseconds: far too slow for 1 kbps |
| B. Photodiode + divider straight to GPIO | Fast | Small swing; the GPIO threshold may not separate on from off, especially under room light |
| C. Photodiode + LM358 (as built) | Fast and a clear logic swing | Supply and gain must keep the output within 3.3 V (FN4) |

## Decision
C: a reverse-biased photodiode with a 10 kΩ resistor, amplified by an LM358 into GPIO 27.

## Consequences
- The report is inconsistent about whether the LM358 made it into the final build (FN3).
- A comparator with hysteresis would resist flicker better than a plain amplifier (B5).
