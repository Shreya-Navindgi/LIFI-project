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
2. Convert each character to its 8-bit ASCII code, most significant bit first; reject anything outside printable ASCII.
3. Frame (rewrite only: preamble `10101010`, start byte `0x7E`, length byte; [ADR-004](../05-decisions/ADR-004-framing-and-resync.md)), then Manchester-encode: `1` → LOW then HIGH, `0` → HIGH then LOW.
4. For each half-bit, set GPIO 17 at its due time. The original used `time.sleep`; the rewrite busy-waits on `time.perf_counter_ns` (FN8).
5. Leave the pin LOW (LEDs off) and release it with `GPIO.cleanup()`.

## Config
| Key | Default | Why this value | Where it is set |
|---|---|---|---|
| TX pin | GPIO 17 (BCM) | As wired | Report p. 17; paper §IV-B |
| Half-bit time | 500 µs (rewrite default; original not stated) | 1 kbps, the paper's estimate; must match B6 exactly | `--half-bit-us` in `src/transmitter.py` |
| Bit order | MSB first | Common choice; must match B6 | `src/manchester.py` |

## State
None between messages.

## Errors
| Case | What happens now | What should happen | Log event |
|---|---|---|---|
| Non-ASCII character | Rewrite rejects it with a message and exit 1 | Same | `encode_failed` |
| A half-bit starts late under load | Rewrite logs it when more than a quarter half-bit late (FN8) | Hardware PWM/DMA (`pigpio` waves) if it happens often | `timing_slip` |
| Script killed mid-message | Rewrite turns the LEDs off and cleans up in a `finally` block | Same | `tx_aborted` |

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
As-is: lost with the borrowed Raspberry Pi (FN12). **Rewrite:** `src/transmitter.py` (GPIO and timing, not yet run on a Pi) and `src/manchester.py` (encoding, tested).

## Open questions
- What half-bit time did the original use? The paper's "approximately 1 kbps" suggests 0.5 ms, the rewrite's default.
- Can the rewrite's busy-wait hold 500 µs on a Pi 4 while the receiver runs on the same CPU? `timing_slip` will show it.
