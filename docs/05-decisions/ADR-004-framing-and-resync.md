# ADR-004 Frame each message and resync the receiver on early edges

**Status:** Accepted (new in the rewrite, 2026-12-10; not in the original design)
**Blocks:** B1, B6

## Context
Manchester coding (ADR-001) keeps bits in time, but it doesn't say where a **byte** or a **message** starts. The report and paper describe no start pattern (FN9). A receiver that aligns on the first rising edge it sees is thrown off by a single noise spike before the message: every pair after it is shifted by half a bit, and the text comes out as garbage. The original timing used `time.sleep`, which can overshoot on Linux (FN8).

## Options
| Option | For | Against |
|---|---|---|
| A. No framing (as documented) | Simplest | Late start or one spike before the message loses the whole message |
| B. UART-style start and stop bits per byte | Standard, well known | Extra bits per byte; still needs a known idle level |
| C. One frame per message: preamble `10101010`, start byte `0x7E`, length byte; receiver tries each early rising edge until it finds the start byte | Finds the message even after missing edges or a spike; the length says when to stop | 3 bytes of overhead per message (24 of 40 bits for "HI") |

## Decision
C, in `src/manchester.py` and `src/receiver.py`. The transmitter also busy-waits on `time.perf_counter_ns` instead of sleeping, and logs `timing_slip` when a half-bit runs more than a quarter late.

## Consequences
- The tests show a receiver that misses the first 3 preamble bits still decodes the message.
- This fixes alignment, not threshold errors: under room light the as-built fixed threshold still flips levels inside the message (F2, FN14).
- The frame format is now part of contract K2; any other transmitter must use it.
