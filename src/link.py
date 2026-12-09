"""Run the whole link in one process: B1 encode -> simulated B2-B5 -> B6 decode.

REWRITE (original scripts lost, FN12). Writes every step to logs/flow.jsonl.

    python src/link.py "HI"                          # 1 m, dark room
    python src/link.py "HI" --distance 2.5           # near the edge of range
    python src/link.py "HI" --ambient 0.6            # bright, flickering room light
    python src/link.py "HI" --blocked                # something in the beam
Exit status 0 when the text arrives unchanged, 1 otherwise.
"""
import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import manchester
from channel_sim import SimLink
from flowlog import FlowLog
from receiver import decode_samples
from transmitter import build_levels

ROOT = Path(__file__).resolve().parent.parent


def main(argv=None):
    ap = argparse.ArgumentParser(description="Simulated Li-Fi link")
    ap.add_argument("message")
    ap.add_argument("--distance", type=float, default=1.0, help="metres")
    ap.add_argument("--ambient", type=float, default=0.0, help="0 = dark, 1 = very bright")
    ap.add_argument("--blocked", action="store_true")
    ap.add_argument("--adaptive", action="store_true", help="to-be receiver: threshold follows room light")
    ap.add_argument("--half-bit-us", type=int, default=500, help="500 us = 1 kbps, the paper's estimate")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--log", default=str(ROOT / "logs/flow.jsonl"))
    a = ap.parse_args(argv)

    log = FlowLog(app="lifi-sim", path=a.log)
    trace = log.new_trace("m")                              # m- = one message
    start = time.perf_counter()
    try:
        levels = build_levels(a.message, a.half_bit_us, log, trace)            # B1
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        log.close()
        return 1
    log.event(trace, "B1", 5, "tx_done", {"half_bits": len(levels)},
              duration_ms=len(levels) * a.half_bit_us / 1000)                  # air time at this rate
    link = SimLink(a.distance, a.ambient, a.blocked, a.half_bit_us, a.seed, a.adaptive)
    samples = link.run(levels, log, trace)                                     # B2-B5
    text, info = decode_samples(samples, a.half_bit_us, log, trace)           # B6
    log.close()
    ok = text == a.message
    print(f"sent {a.message!r} -> received {text!r} "
          f"({info['invalid']} invalid pairs, {info['errors']} bad chars) in {(time.perf_counter() - start) * 1000:.0f} ms")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
