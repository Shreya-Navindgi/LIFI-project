# 06 Run and test

## Status

The original scripts are **lost** (FN12): they were only on a Raspberry Pi borrowed from the college, which has been returned. The code in `src/` is a **rewrite** from the documented design. The encoder, decoder and framing are tested; the GPIO parts of `transmitter.py` and `receiver.py` have not yet run on a Pi. `src/channel_sim.py` simulates the hardware (B2-B5) with assumed parameters.

## Run it without hardware

```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m pytest tests                                  # 12 passed
python src/link.py "HI"                                 # F1: works at 1 m
python src/link.py "HI" --ambient 0.2                   # F2: room light, fixed threshold, fails (exit 1)
python src/link.py "HI" --blocked                       # F3: no signal (exit 1)
python src/link.py "HI" --ambient 0.2 --adaptive        # F4: same light, adaptive threshold, works
python src/sweep.py                                     # simulated range graph
```

The four `link.py` runs above made [logs/flow.sample.jsonl](../logs/flow.sample.jsonl) (run them about a second apart so each gets its own run ID).

## Run it on a Raspberry Pi (untested)

```bash
sudo apt install python3-rpi.gpio          # Raspberry Pi OS usually has it already
python3 src/receiver.py                     # terminal 1: waits up to 30 s for light on GPIO 27
python3 src/transmitter.py "HI"             # terminal 2: blinks the LEDs on GPIO 17
```

Wiring: see [B2](blocks/B2-led-driver.md) (GPIO 17 → 1 kΩ → 2N2222A → 3 LEDs, 220 Ω to +5 V) and [B4](blocks/B4-photodiode-front-end.md), [B5](blocks/B5-lm358-amplifier.md) (photodiode + 10 kΩ → LM358 → GPIO 27). Check the LM358's output stays under 3.3 V before connecting GPIO 27 (FN4).

## Tests

12 tests in `tests/test_manchester.py`:

| Test | Checks |
|---|---|
| `test_k1_rejects_non_ascii` | Only printable ASCII is accepted |
| `test_k2_encode_H` | `H` encodes to `HL LH HL HL LH HL HL HL` |
| `test_k2_every_bit_has_a_mid_transition` | Every bit has its transition; LEDs on exactly 50 % of the time |
| `test_k6_decode_from_samples` | GPIO 27 samples with idle before and after decode to "HI" |
| `test_k7_roundtrip_hello_world` | encode → decode gives back "Hello World" |
| `test_empty_input` | Empty text, and no samples (no signal) |
| `test_invalid_pair_is_counted` | A HIGH-HIGH pair is flagged |
| `test_broken_input_garbled_char_shows_question_mark` | A damaged character comes back as `?` |
| `test_late_start_still_syncs_on_start_byte` | Missing the first 3 preamble bits still decodes |
| `test_f1_one_metre_dark_room`, `test_f2_bright_room_breaks_fixed_threshold`, `test_f3_blocked_beam` | The simulated flows end as documented |

## Simulated range

`python src/sweep.py` sends "Hello World" 40 times at each of 8 distances in 4 conditions and writes `data/output/sim_range.csv` and `docs/img/sim-range.png`.

![Simulated range](img/sim-range.png)

| Condition (simulated) | Works reliably up to |
|---|---|
| Dark room, fixed threshold (as built) | 1.5 m (40 % at 2 m) |
| 20 % room light, fixed threshold (as built) | Never |
| 20 % room light, adaptive threshold (to-be) | 1.5 m (52 % at 2 m) |
| 60 % room light, adaptive threshold (to-be) | 1 m (95 % at 1.5 m) |

These come from the assumed parameters at the top of `src/channel_sim.py`, not from measurement. What carries over to real hardware is the shape: a fixed threshold is the first thing room light breaks.

## What still needs hardware

- Run F1-F3 on a real Pi with the rewritten scripts, and save that log as the sample.
- Measure SC1-SC4 ([01](01-problem.md)) and replace the simulated graph with measured points.
