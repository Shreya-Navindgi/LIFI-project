# 06 Run and test

## Status

The transmitter and receiver scripts are on the team's Raspberry Pi and **not in this repo yet** (FN12). Until they are copied into `src/`, nothing here can be run, and there are no tests or flow log.

## Getting the scripts off the Pi

1. Boot the Pi, or put its SD card in a laptop: the scripts are on the Linux partition (`rootfs`), usually under `/home/pi/`.
2. Find them: `find /home -name "*.py" -newer /etc/hostname | xargs grep -l "GPIO"`
3. Copy them into `src/` as `transmitter.py` and `receiver.py`, check they hold no passwords or Wi-Fi keys, and commit.

## Run it on the Pi (once the scripts are in `src/`)

```bash
sudo apt install python3-rpi.gpio          # Raspberry Pi OS usually has it already
python3 src/receiver.py                     # terminal 1: waits for light on GPIO 27
python3 src/transmitter.py "HI"             # terminal 2: blinks the LEDs on GPIO 17
```

Wiring: see [B2](blocks/B2-led-driver.md) (GPIO 17 → 1 kΩ → 2N2222A → 3 LEDs, 220 Ω to +5 V) and [B4](blocks/B4-photodiode-front-end.md), [B5](blocks/B5-lm358-amplifier.md) (photodiode + 10 kΩ → LM358 → GPIO 27). Check the LM358's output stays under 3.3 V before connecting GPIO 27 (FN4).

## Tests to add with the code

| Test | What it checks | Needs hardware? |
|---|---|---|
| `test_k1_rejects_non_ascii` | B1 refuses characters outside ASCII 32-126 | No |
| `test_k2_encode_H` | `H` encodes to `HL LH HL HL LH HL HL HL` | No |
| `test_k6_decode_from_samples` | B6 decodes a recorded list of GPIO 27 samples | No |
| `test_k7_roundtrip_hello_world` | encode → decode gives back "Hello World" | No |
| Invalid pair | A HIGH-HIGH pair is counted as `invalid_symbol` | No |
| SC1-SC4 | Error rate, range, data rate, ambient light ([01](01-problem.md)) | Yes |

The no-hardware tests need the encoder and decoder written as plain functions, separate from the GPIO calls. If the Pi scripts mix them, that split is the first change to make.

## What was run, and what wasn't

- **Run:** nothing in this dossier; it is built from the report, paper and slides only.
- **Per the paper:** "Hello World" sent and received up to 2 m indoors on a Raspberry Pi 4 Model B, about 1 kbps estimated, no figures recorded (FN1).
