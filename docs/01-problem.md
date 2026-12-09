# 01 Problem

## Users

| Actor | What they do with it |
|---|---|
| Sender | Types a short text message on the Raspberry Pi; the transmitter sends it as light |
| Receiver operator | Watches the terminal where the decoded message appears |
| Facility planner (the report's target) | Wants short-range data links in places where radio is unwanted: hospitals, aircraft cabins, secure rooms |
| Maintainer (our team) | Aligns the LEDs and photodiode, tunes the timing |

## Need

Radio links (Wi-Fi, Bluetooth) crowd the spectrum, interfere with sensitive equipment and leak through walls. The project needs a cheap, short-range link that carries data on visible light instead, so it can't be picked up outside the line of sight and doesn't disturb RF equipment (report ch. 3.1; paper §III-A).

## Rules

1. **Encoding:** each bit becomes two half-bits with a transition in the middle: `1` = LOW then HIGH, `0` = HIGH then LOW (Manchester, report ch. 4).
2. **Characters:** text is sent as 8-bit ASCII, most significant bit first (assumed; the report says "converts text to binary").
3. **Light = HIGH:** GPIO 17 HIGH turns the LEDs on; light on the photodiode gives HIGH on GPIO 27.
4. **A received pair with no mid-bit transition** (HIGH-HIGH or LOW-LOW) is not a valid symbol and means an error.
5. **One direction only:** transmitter to receiver; there is no acknowledgement.

## Success criteria

The project report and paper give no measured figures (finding FN1). These are the targets a re-run should measure:

| # | Criterion | Target | How to measure |
|---|---|---|---|
| SC1 | Bit error rate | ≤ 1 error in 10,000 bits at 1 m, indoor light | Send a known 10,000-bit pattern; count wrong bits |
| SC2 | Range | Error-free "Hello World" at 2 m, as the paper claims | 20 sends at 0.5 m steps from 0.5 to 3 m |
| SC3 | Data rate | ≥ 1 kbps (the paper's estimate) with SC1 met | Shrink the half-bit time until SC1 fails |
| SC4 | Ambient light | SC1 still met under fluorescent lamps and with a window open | Repeat SC1 in both conditions |

## Non-goals

- Two-way communication, networking or acknowledgements.
- High speed (Mbps): standard 5 mm LEDs and a Python timing loop can't reach it.
- Outdoor or sunlight use.
- Error correction (listed as future work).
