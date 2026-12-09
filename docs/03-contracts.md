# 03 Contracts

One row per arrow in the [block view](02-architecture.md#to-be). Examples are worked from the design and checked by the tests. The tests run on the **rewritten** code (the originals were lost, FN12) without hardware; K3-K5 are checked through the simulated hardware path, and need a bench check on a real build.

| ID | From → To | Shape | Example | Owner | Test |
|---|---|---|---|---|---|
| K1 | S0 → B1 | Text string, printable ASCII (32-126), at most 255 characters | `"HI"` | B1 | `tests/test_manchester.py::Contracts::test_k1_rejects_non_ascii` |
| K2 | B1 → B2 | GPIO 17 levels: per bit two half-bits of equal length; `1` = LOW, HIGH; `0` = HIGH, LOW; 8 bits per byte, MSB first. Rewrite adds a frame: preamble `10101010`, start byte `0x7E`, length byte, then the text | `H` (0x48 = `01001000`) → `HL LH HL HL LH HL HL HL` | B1 | `tests/test_manchester.py::Contracts::test_k2_encode_H` |
| K3 | B2 → B3 | LEDs on while GPIO 17 is HIGH, off while LOW; always 50 % on, whatever the text | 80 half-bits for "HI" with framing | B2 | `tests/test_manchester.py::Contracts::test_k2_every_bit_has_a_mid_transition` |
| K4 | B3 → B4 | Light at the photodiode: K3's pulses, falling with the square of distance, plus room light | 1 m, dark room | — | `tests/test_manchester.py::SimulatedLink::test_f1_one_metre_dark_room` |
| K5 | B4 → B5 | Analog voltage at the photodiode/10 kΩ junction: baseline from room light plus a swing from the LEDs | 1000 mV swing at 1 m (simulated) | B4 | `tests/test_manchester.py::SimulatedLink::test_f2_bright_room_breaks_fixed_threshold` |
| K6 | B5 → B6 | Logic level on GPIO 27, 0-3.3 V only: HIGH = light; sampled once per half-bit, idle LOW | Mirrors K2 when the link works | B5 | `tests/test_manchester.py::Contracts::test_k6_decode_from_samples` |
| K7 | B6 → S1 | The decoded text; `?` for a damaged character; plus counts of invalid pairs and bad characters | `HI` (0 invalid, 0 errors) | B6 | `tests/test_manchester.py::Contracts::test_k7_roundtrip_hello_world` |

## Notes from the audit

- **K2:** the convention (`1` = LOW-to-HIGH) is the one the report states (p. 15) and matches IEEE 802.3. If B1 and B6 ever disagree on it, every bit inverts.
- **K2:** the half-bit time is part of the contract, but neither document states it (FN8). The rewrite sets 500 µs (1 kbps, the paper's estimate) as the default on both sides.
- **K2:** the original design had no start pattern (FN9). The rewrite's frame (preamble, `0x7E`, length) lets the receiver find the message even if it misses the first edges ([ADR-004](05-decisions/ADR-004-framing-and-resync.md)).
- **K3:** Manchester keeps the LEDs on exactly half the time, so the room sees no flicker that depends on the message.
- **K6:** the Raspberry Pi's GPIO inputs take 3.3 V at most. If the LM358 ran from 5 V, its high output (about 3.5 V) breaks this contract (FN4).
