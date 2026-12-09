# 02 Architecture

This page is the **one source of truth for block IDs**. Every other file uses the IDs in the Blocks table below.

## Context

```mermaid
flowchart LR
  U([Sender]) -->|types a message| SYS[Li-Fi link: one Raspberry Pi, transmitter and receiver on one breadboard]
  SYS -->|decoded text| O([Receiver operator])
  AMB([Room lighting, sunlight]) -.->|noise| SYS
```

## As-is

What was built, from the report (ch. 4) and the paper (§IV-V). In the docs, "report p." is the page number printed on the report's page; findings use the PDF page, which is one lower. **The Python scripts are not in any repo** (finding FN12); they are on the team's Raspberry Pi. So this page and the block pages describe the design as documented, not as read from code.

| Order | What happens | Where it is described |
|---|---|---|
| 1 | A Python transmitter script turns a text message into bits and Manchester half-bits | Report p. 17; paper §IV-B, §IV-E |
| 2 | It toggles GPIO 17 with `GPIO.output()` and `time.sleep()` for each half-bit | Report p. 17 |
| 3 | GPIO 17 drives a 2N2222A transistor that switches three white 5 mm LEDs | Report p. 17 |
| 4 | Light crosses free space, up to about 2 m, indoors | Paper §IV-D, §V-A |
| 5 | A reverse-biased photodiode in a 10 kΩ divider turns light into a voltage | Report p. 18 |
| 6 | An LM358 op-amp brings that voltage to logic levels on GPIO 27 | Report p. 18 (but not in the report's block diagram, FN3) |
| 7 | A Python receiver script reads GPIO 27, decodes the Manchester pairs and prints the text | Report p. 18; paper §IV-E |

Both scripts run on **the same Raspberry Pi 4 Model B** (paper §V-A), in parallel or one after the other (report p. 18).

## To-be

```mermaid
flowchart LR
  S0[(S0 message input)] -->|K1 text| B1[B1 Transmitter script]
  B1 -->|K2 GPIO17 waveform| B2[B2 LED driver]
  B2 -->|K3 light pulses| B3[B3 Optical channel]
  B3 -->|K4 received light| B4[B4 Photodiode front end]
  B4 -->|K5 analog voltage| B5[B5 LM358 amplifier]
  B5 -->|K6 GPIO27 logic level| B6[B6 Receiver script]
  B6 -->|K7 decoded text| S1[(S1 terminal output)]
```

The to-be keeps the hardware as built, except B5's threshold, which should follow the room light (FN14). In software it adds what was missing: a frame so the receiver knows where the message begins (FN9, ADR-004), a flow log with block and step for every event, and tests that run without hardware. The rewrite in `src/` implements the software side; `src/channel_sim.py` simulates B2-B5.

## Blocks

| ID | Block | Responsibility | Hardware / software | Who |
|---|---|---|---|---|
| B1 | Transmitter script | Turns text into Manchester half-bits and toggles GPIO 17 with fixed timing | Python 3, RPi.GPIO | Shreya (Python encoding/decoding) |
| B2 | LED driver | Switches three white LEDs from one GPIO pin | 1 kΩ, 2N2222A NPN, 3 × white 5 mm LED, 220 Ω, +5 V | Team |
| B3 | Optical channel | Carries the light pulses through free space | Line of sight, ≤ 2 m, indoor | — |
| B4 | Photodiode front end | Turns light into a voltage | Reverse-biased photodiode, 10 kΩ divider | Shreya (receiver circuit) |
| B5 | LM358 amplifier | Brings the photodiode voltage to clean logic levels for GPIO 27 | LM358 op-amp | Shreya (receiver circuit) |
| B6 | Receiver script | Samples GPIO 27, decodes Manchester pairs into bytes and text, prints it | Python 3, RPi.GPIO | Shreya (Python encoding/decoding) |

## Stores

| ID | Store | Lifetime | Committed? |
|---|---|---|---|
| S0 | Message typed or passed to the transmitter | One run | No |
| S1 | Terminal output on the Pi | One run | No |
