# B1 Transmitter script

**Responsibility (one sentence):** turn a text message into Manchester-encoded half-bits and play them out on GPIO 17 with fixed timing.
**Not responsible for:** driving the LEDs' current (B2).

**My part (Shreya):** the Python encoding and decoding.

## Inputs
| Name | From | Shape / type | Example | Required? |
|---|---|---|---|---|
| Message | S0 | K1 | `"HI"` | Yes |

## Outputs
| Name | To | Shape / type | Example |
|---|---|---|---|
| GPIO 17 waveform | B2 | K2 | `H` = `01001000` → `HL LH HL HL LH HL HL HL` |

## Steps
1. Set up GPIO 17 as an output with RPi.GPIO (`GPIO.setmode(GPIO.BCM)`, `GPIO.setup(17, GPIO.OUT)`).
2. Convert each character to its 8-bit ASCII code, most significant bit first.
3. Manchester-encode: `1` → LOW then HIGH, `0` → HIGH then LOW.
4. For each half-bit, `GPIO.output(17, level)` then `time.sleep(half_bit)`.
5. Leave the pin LOW (LEDs off) and release it with `GPIO.cleanup()`.

## Config
| Key | Default | Why this value | Where it is set |
|---|---|---|---|
| TX pin | GPIO 17 (BCM) | As wired | Report p. 17; paper §IV-B |
| Half-bit time | not stated; about 0.5 ms for the paper's ~1 kbps estimate | Must match B6 exactly | Script (on the Pi), FN8 |
| Bit order | MSB first (assumed) | Common choice; must match B6 | Script (on the Pi) |

## State
None between messages.

## Errors
| Case | What happens now | What should happen | Log event |
|---|---|---|---|
| Non-ASCII character | Unknown (code not in repo) | Reject with a message | `encode_failed` |
| `time.sleep` overshoots under load | Half-bits stretch; receiver may misread (FN8) | Busy-wait on a monotonic clock, or use hardware PWM/DMA | `timing_slip` |
| Script killed mid-message | LEDs may stay on | `GPIO.cleanup()` in a `finally` block | `tx_aborted` |

## Log events
| event | when | fields |
|---|---|---|
| `tx_started` | step 1 | `counts.chars`, `counts.half_bit_us` |
| `encoded` | step 3 | `counts.bits`, `counts.half_bits` |
| `encode_failed` | step 2 | error text |
| `timing_slip` | step 4 | `counts.max_overshoot_us` |
| `tx_done` | step 5 | `counts.half_bits`; `duration_ms` |
| `tx_aborted` | step 5 | error text |

## Code
As-is: on the team's Raspberry Pi, not in any repo (FN12). To-be: `src/transmitter.py`.

## Open questions
- What half-bit time was used? The paper's "approximately 1 kbps" suggests 0.5 ms.
- Was there a start pattern before the first byte (FN9)?
