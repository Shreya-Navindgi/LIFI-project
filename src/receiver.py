"""B6 Receiver script: GPIO 27 (photodiode + LM358) -> Manchester pairs -> text.

REWRITE of the lost original (FN12), from the report (p. 18) and paper (IV-C, IV-E).
The hardware path is NOT yet tested on a Raspberry Pi; the decoding is tested in tests/.

    python3 src/receiver.py                         # on the Pi; start it before the transmitter
"""
import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import manchester
from flowlog import FlowLog

RX_PIN = 27          # BCM numbering; LM358 output, must stay <= 3.3 V (FN4)
MAX_RESYNC = 32      # rising edges to try as the alignment: covers the 8-bit preamble twice over
ROOT = Path(__file__).resolve().parent.parent


def decode_samples(samples, half_bit_us, log=None, trace=None):
    """B6 steps 1-4 on a list of sampled levels (one per half-bit, idle LOW first).
    Aligns on the first rising edge: idle is LOW and the preamble starts with a 1
    (LOW then HIGH), so that edge is the middle of the first bit."""
    if log:
        log.event(trace, "B6", 1, "rx_started", {"half_bit_us": half_bit_us})
    edges = [i for i in range(len(samples)) if samples[i] == 1 and (i == 0 or samples[i - 1] == 0)]
    if not edges:
        if log:
            log.event(trace, "B6", 1, "no_signal", {"samples": len(samples)}, error="no light edge seen")
        return None, {"invalid": 0, "errors": 0, "bits": 0, "reason": "no_signal"}
    # A noise spike before the message gives a false first edge and shifts every pair by
    # half a bit. So try each early rising edge as the alignment, and keep the first one
    # that finds the start byte (resync, ADR-004).
    for first in edges[:MAX_RESYNC]:
        levels = [0] + samples[first:]       # put back the LOW first half of that bit
        bits, invalid = manchester.decode_pairs(levels)
        text, info = manchester.find_frame(bits)
        if text is not None:
            break
    if text is not None:                     # idle LOW after the frame is not an error
        end = info["start"] + 16 + 8 * info["length"]
        invalid = [p for p in invalid if p < end]
    if log:
        log.event(trace, "B6", 2, "pair_sampled", {"pairs": len(bits)})
        if invalid:
            log.event(trace, "B6", 3, "invalid_symbol", {"invalid": len(invalid), "position": invalid[0]})
    info["invalid"], info["bits"] = len(invalid), len(bits)
    if text is None:
        if log:
            log.event(trace, "B6", 3, "sync_lost", {"invalid": len(invalid)}, error=info["reason"])
        return None, info
    if log:
        if info["errors"]:
            log.event(trace, "B6", 4, "bad_char", {"errors": info["errors"]})
        log.event(trace, "B6", 4, "message_decoded",
                  {"chars": info["length"], "bits": len(bits), "errors": info["errors"], "invalid": len(invalid)})
    return text, info


def capture(gpio, half_bit_us, timeout_s, idle_half_bits=24):
    """B6 steps 1-2 on hardware: wait for the first rising edge, then sample the middle of
    every half-bit until the line has been LOW for idle_half_bits."""
    step = half_bit_us * 1000
    deadline = time.perf_counter_ns() + int(timeout_s * 1e9)
    while gpio.input(RX_PIN) == 0:
        if time.perf_counter_ns() > deadline:
            return []
    t0 = time.perf_counter_ns() + step // 2        # middle of the HIGH half after the edge
    samples, quiet, i = [1], 0, 1
    while quiet < idle_half_bits:
        due = t0 + i * step
        while time.perf_counter_ns() < due:
            pass
        level = gpio.input(RX_PIN)
        samples.append(level)
        quiet = quiet + 1 if level == 0 else 0
        i += 1
    return [0] * 2 + samples


def main(argv=None):
    ap = argparse.ArgumentParser(description="Li-Fi receiver (Raspberry Pi)")
    ap.add_argument("--half-bit-us", type=int, default=500)
    ap.add_argument("--timeout", type=float, default=30.0, help="seconds to wait for light")
    a = ap.parse_args(argv)
    import RPi.GPIO as GPIO            # only on the Pi
    log = FlowLog(app="lifi-rx", path=str(ROOT / "logs/flow.jsonl"))
    trace = log.new_trace("m")
    GPIO.setmode(GPIO.BCM)
    GPIO.setup(RX_PIN, GPIO.IN)
    try:
        samples = capture(GPIO, a.half_bit_us, a.timeout)
        text, info = decode_samples(samples, a.half_bit_us, log, trace)
    finally:
        GPIO.cleanup()
        log.close()
    if text is None:
        print(f"no message ({info.get('reason')})", file=sys.stderr)
        return 1
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
