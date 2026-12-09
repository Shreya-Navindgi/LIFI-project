# Li-Fi: high-accuracy wireless data transmission with visible light

**What it does:** sends a text message from a Raspberry Pi to itself through the air as flashes of light. A Python script Manchester-encodes the text and blinks three white LEDs through a 2N2222A transistor (GPIO 17); a photodiode and an LM358 op-amp pick the light up on GPIO 27, and a second script decodes it back to text.

**Why it exists:** a cheap, short-range data link that doesn't use radio, for places where RF is unwanted or a security risk: hospitals, aircraft cabins, secure rooms.

**Status of the code (as-is):** built and demonstrated in 2025 on a Raspberry Pi 4 Model B: "Hello World" up to about 2 m indoors, about 1 kbps (paper estimate). **The original Python scripts are lost:** they lived only on a Raspberry Pi borrowed from the college, which has been returned (finding FN12).

**The code in `src/` is a REWRITE**, done in December 2026 from the design in the report and paper, not the original code. It keeps the documented design (GPIO 17/27, Manchester, `1` = LOW then HIGH, 8-bit ASCII) and adds a message frame and resync ([ADR-004](docs/05-decisions/ADR-004-framing-and-resync.md)). The encoder and decoder are tested; the GPIO scripts have **not yet been run on a Raspberry Pi**. A simulator (`src/channel_sim.py`, assumed parameters) stands in for the LEDs, light path, photodiode and LM358, so the whole link runs and writes a flow log on any laptop.

**My part:** I (Shreya R Navindgi) worked on the **receiver circuit** (photodiode and LM358, blocks [B4](docs/blocks/B4-photodiode-front-end.md) and [B5](docs/blocks/B5-lm358-amplifier.md)), the **Python encoding and decoding** ([B1](docs/blocks/B1-transmitter-script.md), [B6](docs/blocks/B6-receiver-script.md)), and the **report and paper**. Mini project (Project Work-1), BMS College of Engineering, 2024-25, with Shivansh B, Shrijani Bonthala and Siri Nandihalli, guided by Dr Poornima G. Original documents: [Shivansh1969/LiFi](https://github.com/Shivansh1969/LiFi). Shivansh B, Shrijani Bonthala and Siri Nandihalli agreed to this dossier (2026-12-09).

## Run it

On any laptop (no hardware):

```bash
pip install -r requirements.txt
python -m pytest tests                      # 12 tests: encoding, decoding, framing, simulated link
python src/link.py "HI"                     # whole link, simulated; writes logs/flow.jsonl
python src/link.py "HI" --ambient 0.2       # room light breaks the fixed threshold
python src/sweep.py                         # simulated range graph -> docs/img/sim-range.png
```

On a Raspberry Pi wired as in [B2](docs/blocks/B2-led-driver.md) and [B5](docs/blocks/B5-lm358-amplifier.md) (untested):

```bash
python3 src/receiver.py                     # terminal 1: listens on GPIO 27
python3 src/transmitter.py "HI"             # terminal 2: blinks the LEDs on GPIO 17
```

## Simulated performance

![Simulated range](docs/img/sim-range.png)

Simulated with assumed parameters, not measured. It shows the as-built receiver's weak point: with a fixed LM358 threshold, even moderate room light makes the link fail at every distance (FN14); a threshold that follows the room light restores it.

## Read in this order

| # | File | What it answers |
|---|---|---|
| 1 | [docs/01-problem.md](docs/01-problem.md) | Who it's for, the encoding rules, how we'd know it works |
| 2 | [docs/02-architecture.md](docs/02-architecture.md) | As-is and to-be; block IDs B1-B6 |
| 3 | [docs/blocks/](docs/blocks/) | One page per block: two scripts, four pieces of hardware |
| 4 | [docs/03-contracts.md](docs/03-contracts.md) | Every arrow: what crosses it, with an example |
| 5 | [docs/04-flows.md](docs/04-flows.md) | Sending "HI", ambient-light errors, a blocked beam |
| 6 | [docs/05-decisions/](docs/05-decisions/) | Why Manchester, a transistor driver, photodiode + LM358; framing in the rewrite |
| 7 | [logs/flow.sample.jsonl](logs/flow.sample.jsonl) | Four runs of the rewritten code over the simulated link |
| 8 | [docs/06-run-and-test.md](docs/06-run-and-test.md), [07-risks.md](docs/07-risks.md), [08-findings.md](docs/08-findings.md) | Run and test, risks, 14 findings |
| 9 | [docs/references/](docs/references/) | Project report, IEEE paper and slides (emails and university numbers blacked out) |

## Layout

```text
README.md, REVIEW.md
docs/01-problem … 08-findings, blocks/B1-B6, 05-decisions/ADR-001…003
docs/references/           project-report.pdf, ieee-paper.pdf, slides.pdf
src/manchester.py          encoding, framing, decoding (pure, tested)          REWRITE
src/transmitter.py         B1 on the Pi: GPIO 17, busy-wait timing             REWRITE, untested on hardware
src/receiver.py            B6 on the Pi: GPIO 27, resync, decode               REWRITE, untested on hardware
src/channel_sim.py         B2-B5 simulated (assumed parameters)
src/link.py, src/sweep.py  whole link in one process; simulated range sweep
src/flowlog.py             flow log writer (from the dossier template)
tests/test_manchester.py   contracts K1-K7, error cases, simulated flows
logs/flow.sample.jsonl     F1-F4 from the rewritten code over the simulator
data/output/sim_range.csv, docs/img/sim-range.png   simulated range sweep
```

## What's missing, and why

The original code can't be recovered (FN12), so the code, tests and flow log here come from a rewrite, run over a simulator. What still needs real hardware: running `transmitter.py` and `receiver.py` on a Pi, and measuring SC1-SC4 ([01](docs/01-problem.md)). Everything that the report, paper and slides support is here; [docs/06](docs/06-run-and-test.md) lists exactly what to add.

AI use: the docs and the rewritten code were drafted with Claude (Anthropic) from the report, the IEEE paper and the slides; every file reviewed by me. I did the original encoding and decoding, so the rewrite follows the design I worked on, but it is new code.
