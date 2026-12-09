"""Simulated range sweep: how often "Hello World" arrives intact, by distance and room light.

SIMULATED with the ASSUMED parameters in channel_sim.py; not a measurement (FN1). It shows
what to measure on real hardware (SC2, SC4) and how the fixed LM358 threshold behaves.

    python src/sweep.py          # writes data/output/sim_range.csv and docs/img/sim-range.png
"""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import manchester
from channel_sim import SimLink
from receiver import decode_samples

ROOT = Path(__file__).resolve().parent.parent
MESSAGE = "Hello World"
TRIALS = 40
DISTANCES = [0.5, 1.0, 1.5, 2.0, 2.25, 2.5, 2.75, 3.0]
CASES = [(0.0, False, "dark room, fixed threshold (as built)"),
         (0.2, False, "room light 20 %, fixed threshold (as built)"),
         (0.2, True, "room light 20 %, adaptive threshold (to-be)"),
         (0.6, True, "room light 60 %, adaptive threshold (to-be)")]


def run():
    levels = manchester.encode(manchester.frame(MESSAGE))
    rows = []
    for amb, adaptive, _ in CASES:
        for d in DISTANCES:
            ok = 0
            for seed in range(TRIALS):
                text, _ = decode_samples(SimLink(d, amb, seed=seed, adaptive=adaptive).run(levels), 500)
                ok += text == MESSAGE
            rows.append({"ambient": amb, "adaptive": int(adaptive), "distance_m": d,
                         "success_pct": round(100 * ok / TRIALS, 1)})
    out = ROOT / "data/output/sim_range.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["ambient", "adaptive", "distance_m", "success_pct"])
        w.writeheader()
        w.writerows(rows)
    return rows, out


def plot(rows):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(7, 4))
    for (amb, adaptive, label), colour, style in zip(CASES, ["#4C78A8", "#E45756", "#E45756", "#54A24B"],
                                                     ["-", "-", "--", "--"]):
        pts = [r for r in rows if r["ambient"] == amb and r["adaptive"] == int(adaptive)]
        ax.plot([r["distance_m"] for r in pts], [r["success_pct"] for r in pts], marker="o", color=colour,
                ls=style, label=label)
    ax.axvline(2.0, ls="--", color="grey")
    ax.text(2.05, 88, "paper: works\nup to 2 m", color="grey", fontsize=9)
    ax.set_xlabel("distance (m)")
    ax.set_ylabel(f'"{MESSAGE}" received intact (%)')
    ax.set_ylim(-3, 103)
    ax.set_title("SIMULATED range at 1 kbps (assumed parameters, not measured)", fontsize=10)
    ax.legend(fontsize=8, loc="center left")
    fig.tight_layout()
    out = ROOT / "docs/img/sim-range.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=120)
    return out


if __name__ == "__main__":
    rows, csv_out = run()
    for r in rows:
        print(r)
    print(csv_out, plot(rows))
