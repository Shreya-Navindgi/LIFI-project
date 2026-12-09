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
1. Set up GPIO 27 as an input and wait for the first edge (the start of the message).
2. Sample each half-bit (in the middle of its slot), forming pairs.
3. Decode each pair: LOW-HIGH → `1`, HIGH-LOW → `0`; HIGH-HIGH or LOW-LOW is not a valid symbol.
4. Group bits into 8-bit bytes, MSB first, turn them into ASCII and print the message.

## Config
| Key | Default | Why this value | Where it is set |
|---|---|---|---|
| RX pin | GPIO 27 (BCM) | As wired | Report p. 18; paper §IV-C |
| Half-bit time | Must equal B1's (not stated; about 0.5 ms at ~1 kbps) | Sampling is timed, not clocked by the transmitter | Script (on the Pi), FN8 |
| Edge timeout | Not stated | How long to wait before reporting no signal | Script (on the Pi) |

## State
The bits of the byte being built, and the message so far, until the run ends.

## Errors
| Case | What happens now | What should happen | Log event |
|---|---|---|---|
| No edges (beam blocked, out of range) | Unknown: code not in repo | Time out and print "no signal" | `no_signal` |
| Invalid pair (no mid-bit transition) | Unknown | Count it; resynchronise on the next transition | `invalid_symbol` |
| Started mid-message | Bytes misaligned, garbage text (FN9) | A start pattern before the first byte | `sync_lost` |
| Non-printable byte | Unknown | Show as `?` and count it | `bad_char` |

## Log events
| event | when | fields |
|---|---|---|
| `rx_started` | step 1 | `counts.half_bit_us` |
| `no_signal` | step 1 | `counts.timeout_ms` |
| `pair_sampled` | step 2 | `counts.pairs` |
| `invalid_symbol` | step 3 | `counts.position`, `counts.invalid` |
| `sync_lost` | step 3 | `counts.position` |
| `bad_char` | step 4 | `counts.byte` |
| `message_decoded` | step 4 | `counts.chars`, `counts.bits`, `counts.errors`; `duration_ms` |

## Code
As-is: on the team's Raspberry Pi, not in any repo (FN12). To-be: `src/receiver.py`.

## Open questions
- Did the receiver sample on a timer, or wait for each edge with `GPIO.wait_for_edge`/interrupts? This decides how it copes with timing drift.
- How did it know where the first byte started (FN9)?
