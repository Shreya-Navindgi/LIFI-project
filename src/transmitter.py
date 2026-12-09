"""B1 Transmitter script: text -> Manchester half-bits -> GPIO 17 (LEDs through the 2N2222A).

REWRITE of the lost original (FN12), from the report (p. 17) and paper (IV-B, IV-E).
The hardware path is NOT yet tested on a Raspberry Pi; the encoding is tested in tests/.

    python3 src/transmitter.py "HI"                 # on the Pi
    python3 src/transmitter.py "HI" --half-bit-us 1000
"""
import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import manchester
from flowlog import FlowLog

TX_PIN = 17          # BCM numbering; wired to the 2N2222A base through 1 kOhm (report p. 17)
ROOT = Path(__file__).resolve().parent.parent


def build_levels(message, half_bit_us, log=None, trace=None):
    """B1 steps 2-3: framing + Manchester. Pure: no GPIO."""
    if log:
        log.event(trace, "B1", 1, "tx_started", {"chars": len(message), "half_bit_us": half_bit_us})
    try:
        bits = manchester.frame(message)
    except ValueError as e:
        if log:
            log.event(trace, "B1", 2, "encode_failed", {"chars": len(message)}, error=str(e))
        raise
    levels = manchester.encode(bits)
    if log:
        log.event(trace, "B1", 3, "encoded", {"bits": len(bits), "half_bits": len(levels)})
    return levels


def play(levels, half_bit_us, gpio, log=None, trace=None):
    """B1 step 4: drive GPIO 17. Busy-waits on a monotonic clock instead of time.sleep,
    because sleep can overshoot by a large share of a 500 us half-bit on Linux (FN8)."""
    step = half_bit_us * 1000
    t0 = time.perf_counter_ns()
    worst = 0
    for i, level in enumerate(levels):
        due = t0 + i * step
        while time.perf_counter_ns() < due:
            pass
        worst = max(worst, time.perf_counter_ns() - due)
        gpio.output(TX_PIN, level)
    while time.perf_counter_ns() < t0 + len(levels) * step:
        pass
    gpio.output(TX_PIN, 0)
    if log and worst > step // 4:
        log.event(trace, "B1", 4, "timing_slip", {"max_overshoot_us": worst // 1000})


def main(argv=None):
    ap = argparse.ArgumentParser(description="Li-Fi transmitter (Raspberry Pi)")
    ap.add_argument("message")
    ap.add_argument("--half-bit-us", type=int, default=500)
    a = ap.parse_args(argv)
    import RPi.GPIO as GPIO            # only on the Pi; tests and link.py never import it
    log = FlowLog(app="lifi-tx", path=str(ROOT / "logs/flow.jsonl"))
    trace = log.new_trace("m")
    levels = build_levels(a.message, a.half_bit_us, log, trace)
    GPIO.setmode(GPIO.BCM)
    GPIO.setup(TX_PIN, GPIO.OUT, initial=0)
    t = log.timer()
    try:
        play(levels, a.half_bit_us, GPIO, log, trace)
        log.event(trace, "B1", 5, "tx_done", {"half_bits": len(levels)}, duration_ms=t())
    except KeyboardInterrupt:
        log.event(trace, "B1", 5, "tx_aborted", {}, error="interrupted")
        return 1
    finally:
        GPIO.output(TX_PIN, 0)          # never leave the LEDs on
        GPIO.cleanup()
        log.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
