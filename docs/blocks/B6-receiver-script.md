# B6 Receiver script

**Responsibility (one sentence):** read GPIO 27, recover each Manchester bit from its mid-bit transition, rebuild the bytes and print the text.
**Not responsible for:** the analog signal quality (B4, B5).

**My part (Shreya):** the Python encoding and decoding.

## Inputs
| Name | From | Shape / type | Example | Required? |
|---|---|---|---|---|
| Logic level | B5 | K6 | GPIO 27 HIGH / LOW | Yes |

## Outputs
| Name | To | Shape / type | Example |
|---|---|---|---|
| Decoded text | S1 | K7 | `HI` printed on the terminal |

## Steps
1. Set up GPIO 27 as an input and wait for a rising edge; if none comes before the timeout, report no signal.
2. Sample the middle of each half-bit until the line has been idle LOW for 24 half-bits, and form pairs. The rewrite tries each early rising edge as the alignment until it finds the start byte ([ADR-004](../05-decisions/ADR-004-framing-and-resync.md)).
3. Decode each pair: LOW-HIGH → `1`, HIGH-LOW → `0`; HIGH-HIGH or LOW-LOW is not a valid symbol.
4. After the start byte, read the length, group the bits into 8-bit bytes (MSB first), turn them into ASCII and print the message; a damaged character shows as `?`.

## Config
| Key | Default | Why this value | Where it is set |
|---|---|---|---|
| RX pin | GPIO 27 (BCM) | As wired | Report p. 18; paper §IV-C |
| Half-bit time | 500 µs, must equal B1's | Sampling is timed, not clocked by the transmitter | `--half-bit-us` in `src/receiver.py` |
| Edge timeout | 30 s | Time to start the transmitter after the receiver | `--timeout` in `src/receiver.py` |
| `MAX_RESYNC` | 32 rising edges | Covers the 8-bit preamble twice over | `src/receiver.py` |

## State
The bits of the byte being built, and the message so far, until the run ends.

## Errors
| Case | What happens now | What should happen | Log event |
|---|---|---|---|
| No edges (beam blocked, out of range) | Rewrite: "no message", exit 1 (F3) | Same | `no_signal` |
| Invalid pair (no mid-bit transition) | Rewrite: counted; the bit is unknown | Same | `invalid_symbol` |
| No start byte found | Rewrite: "no message", exit 1 (F2) | Same | `sync_lost` |
| Damaged or non-printable byte | Rewrite: shown as `?` and counted | Same | `bad_char` |

## Log events
| event | when | fields |
|---|---|---|
| `rx_started` | step 1 | `counts.half_bit_us` |
| `no_signal` | step 1 | `counts.samples`, error text |
| `pair_sampled` | step 2 | `counts.pairs` |
| `invalid_symbol` | step 3 | `counts.invalid`, `counts.position` (first bad pair) |
| `sync_lost` | step 3 | `counts.invalid`, error text |
| `bad_char` | step 4 | `counts.errors` |
| `message_decoded` | step 4 | `counts.chars`, `counts.bits`, `counts.errors`, `counts.invalid` |

## Code
As-is: lost with the borrowed Raspberry Pi (FN12). **Rewrite:** `src/receiver.py` (`capture` reads GPIO, not yet run on a Pi; `decode_samples` is tested) and `src/manchester.py`.

## Open questions
- Polling GPIO 27 in Python while the transmitter busy-waits on the same Pi shares one CPU. On real hardware, run them on separate cores (`taskset`) or on two Pis (FN10).
