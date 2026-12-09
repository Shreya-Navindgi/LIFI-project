# ADR-001 Encode bits with Manchester coding

**Status:** Accepted (as built; reconstructed from the report and paper, 2026-12-09)
**Blocks:** B1, B6

## Context
The transmitter and receiver have no shared clock wire: the receiver only sees light. With plain on/off keying (light = 1, dark = 0), a long run of identical bits is a flat line, and the receiver loses count of how many bits went by. The report cites Ramesh and Udaykumar's Raspberry Pi Li-Fi work as the source of the choice (report p. 11).

## Options
| Option | For | Against |
|---|---|---|
| A. On/off keying (NRZ) | Simplest; one slot per bit, so twice the data rate | Long runs of 0s or 1s lose synchronisation; the average light level depends on the data |
| B. Manchester (as built) | A transition in every bit, so the receiver can re-time itself; average light is constant (50 % on), so no flicker that depends on the data | Needs two slots per bit: half the data rate for the same LED speed |
| C. UART-style framing (start bit, 8 bits, stop bit) | Standard; byte boundaries built in | Still NRZ inside the byte; needs accurate timing on both sides |

## Decision
B. `1` = LOW then HIGH, `0` = HIGH then LOW.

## Consequences
- At about 1 kbps, the LEDs switch every 0.5 ms.
- Manchester re-times bits but does not mark where a **byte** starts; without a start pattern, a receiver that misses the first edge decodes garbage (FN9).
- Both scripts ran on one Pi, so the self-clocking benefit was never really tested against two independent clocks (FN10).
