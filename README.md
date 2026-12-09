# Li-Fi: high-accuracy wireless data transmission with visible light

**What it does:** sends a text message from a Raspberry Pi to itself through the air as flashes of light. A Python script Manchester-encodes the text and blinks three white LEDs through a 2N2222A transistor (GPIO 17); a photodiode and an LM358 op-amp pick the light up on GPIO 27, and a second script decodes it back to text.

**Why it exists:** a cheap, short-range data link that doesn't use radio, for places where RF is unwanted or a security risk: hospitals, aircraft cabins, secure rooms.

**Status of the code (as-is):** built and demonstrated in 2025 on a Raspberry Pi 4 Model B: "Hello World" up to about 2 m indoors, about 1 kbps (paper estimate). **The Python scripts are lost:** they lived only on a Raspberry Pi borrowed from the college, which has been returned, and were never put in a repository (finding FN12). So this dossier documents the design from the report, the IEEE paper and the slides; there is no code, tests or flow log.

**My part:** I (Shreya R Navindgi) worked on the **receiver circuit** (photodiode and LM358, blocks [B4](docs/blocks/B4-photodiode-front-end.md) and [B5](docs/blocks/B5-lm358-amplifier.md)), the **Python encoding and decoding** ([B1](docs/blocks/B1-transmitter-script.md), [B6](docs/blocks/B6-receiver-script.md)), and the **report and paper**. Mini project (Project Work-1), BMS College of Engineering, 2024-25, with Shivansh B, Shrijani Bonthala and Siri Nandihalli, guided by Dr Poornima G. Original documents: [Shivansh1969/LiFi](https://github.com/Shivansh1969/LiFi). Shivansh B, Shrijani Bonthala and Siri Nandihalli agreed to this dossier (2026-12-09).

## Run it

The original scripts are lost (FN12). If they are rewritten from this design into `src/`, they would run on a Raspberry Pi like this:

```bash
python3 src/receiver.py                     # terminal 1: listens on GPIO 27
python3 src/transmitter.py "HI"             # terminal 2: blinks the LEDs on GPIO 17
```

## Read in this order

| # | File | What it answers |
|---|---|---|
| 1 | [docs/01-problem.md](docs/01-problem.md) | Who it's for, the encoding rules, how we'd know it works |
| 2 | [docs/02-architecture.md](docs/02-architecture.md) | As-is and to-be; block IDs B1-B6 |
| 3 | [docs/blocks/](docs/blocks/) | One page per block: two scripts, four pieces of hardware |
| 4 | [docs/03-contracts.md](docs/03-contracts.md) | Every arrow: what crosses it, with an example |
| 5 | [docs/04-flows.md](docs/04-flows.md) | Sending "HI", ambient-light errors, a blocked beam |
| 6 | [docs/05-decisions/](docs/05-decisions/) | Why Manchester, why a transistor driver, why photodiode + LM358 |
| 7 | [docs/06-run-and-test.md](docs/06-run-and-test.md), [07-risks.md](docs/07-risks.md), [08-findings.md](docs/08-findings.md) | Run and test, risks, 13 findings |
| 8 | [docs/references/](docs/references/) | Project report, IEEE paper and slides (emails and university numbers blacked out) |

## Layout

```text
README.md, REVIEW.md
docs/01-problem … 08-findings, blocks/B1-B6, 05-decisions/ADR-001…003
docs/references/           project-report.pdf, ieee-paper.pdf, slides.pdf
src/                       transmitter.py and receiver.py go here (from the Pi); flowlog.py from the template
logs/                      flow.sample.jsonl goes here after the first logged run
```

## What's missing, and why

The dossier template asks for source code, tests and a flow log from a real run (R6, R7). The original scripts were lost with the borrowed Raspberry Pi, so these can't be produced from the original project. Everything that the report, paper and slides support is here; [docs/06](docs/06-run-and-test.md) lists exactly what to add.

AI use: drafted with Claude (Anthropic) from the report, the IEEE paper and the slides; every file reviewed by me.
