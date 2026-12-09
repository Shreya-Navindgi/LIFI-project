# 03 Contracts

One row per arrow in the [block view](02-architecture.md#to-be). Examples are worked by hand from the design; the tests are **to add with the code** (the scripts are still on the Pi, FN12), and are written so they run without the hardware.

| ID | From → To | Shape | Example | Owner | Test |
|---|---|---|---|---|---|
| K1 | S0 → B1 | Text string, printable ASCII (32-126) | `"HI"` | B1 | to add: `tests/test_manchester.py::test_k1_rejects_non_ascii` |
| K2 | B1 → B2 | GPIO 17 levels: per bit two half-bits of equal length; `1` = LOW, HIGH; `0` = HIGH, LOW; 8 bits per char, MSB first | `H` (0x48 = `01001000`) → `HL LH HL HL LH HL HL HL` | B1 | to add: `tests/test_manchester.py::test_k2_encode_H` |
| K3 | B2 → B3 | LEDs on while GPIO 17 is HIGH, off while LOW | 16 light/dark slots per character | B2 | to add: bench check with a scope on the LED cathodes |
| K4 | B3 → B4 | Light at the photodiode: K3's pulses, weaker with distance, plus ambient light | Pulses at 0.5 m, room lights on | — | to add: bench check, SC2 range sweep |
| K5 | B4 → B5 | Analog voltage at the photodiode/10 kΩ junction; swings with the light | Steady pattern gives a square-ish wave | B4 | to add: bench check with a scope |
| K6 | B5 → B6 | Logic level on GPIO 27, 0-3.3 V only: HIGH = light | Mirrors K2 when the link works | B5 | to add: `tests/test_manchester.py::test_k6_decode_from_samples` (samples replayed, no hardware) |
| K7 | B6 → S1 | The decoded text, plus a count of invalid symbols | `HI` (0 errors) | B6 | to add: `tests/test_manchester.py::test_k7_roundtrip_hello_world` |

## Notes from the audit

- **K2:** the convention (`1` = LOW-to-HIGH) is the one the report states (p. 15) and matches IEEE 802.3. If B1 and B6 ever disagree on it, every bit inverts and the text is garbage, which is why it is pinned here.
- **K2, K6:** the half-bit time is part of the contract, but neither document states it (FN8). Sender and receiver must use the same value.
- **K2:** there is no start pattern or length, so a receiver that starts late can't find the byte boundaries (FN9). The to-be adds a preamble (for example `10101010` then a start byte).
- **K6:** the Raspberry Pi's GPIO inputs take 3.3 V at most. If the LM358 ran from 5 V, its high output (about 3.5 V) breaks this contract (FN4).
