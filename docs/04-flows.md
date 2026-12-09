# 04 Flows

Each flow is a path through the blocks; a step is `B<n>.<step>` from that block's page. The **Proves it with** event is the log line that shows the flow happened. Filter [logs/flow.sample.jsonl](../logs/flow.sample.jsonl) by its run to see it.

The sample log comes from the **rewritten** code (the originals were lost, FN12) running over the **simulated** hardware path in `src/channel_sim.py`. Its parameters are assumed, not measured, so the flows are real code paths but the analog numbers are a model. [06](06-run-and-test.md) has the commands.

| ID | Flow | Steps | Proves it with | Run in the sample log |
|---|---|---|---|---|
| F1 | Send "HI" at 1 m in a dark room (main flow) | B1.1 → B1.3 → B1.5 → B2.1 → B3.1 → B4.1 → B5.1 → B6.1 → B6.2 → B6.4 | `message_decoded` | `r-20261210-000802` |
| F2 | Room light breaks the fixed threshold | B3.1 → B4.1 → B5.1 → B6.2 → B6.3 | `invalid_symbol` | `r-20261210-000803` |
| F3 | Beam blocked | B1.5 → B3.1 → B6.1 | `no_signal` | `r-20261210-000804` |
| F4 | Same room light, adaptive threshold (to-be receiver) | B3.1 → B5.1 → B6.2 → B6.4 | `message_decoded` | `r-20261210-000805` |

F1 is the main flow; F2 and F3 are error flows; F4 shows the proposed fix for F2 (FN14). Each run is one message, trace `m-000001`.

## F1: send "HI"

```mermaid
sequenceDiagram
  participant B1 as B1 TX script
  participant B2 as B2 LED driver
  participant B3 as B3 Optical channel
  participant B4 as B4 Photodiode
  participant B5 as B5 LM358
  participant B6 as B6 RX script
  B1->>B1: preamble + start byte + length + "HI" = 40 bits, 80 half-bits (encoded)
  B1->>B2: K2 GPIO17 levels, 40 ms at 1 kbps (tx_done)
  B2->>B3: K3 LEDs on 50 % of the time (led_driven)
  B3->>B4: K4 1 m, dark room, SNR 28 dB (channel)
  B4->>B5: K5 1000 mV swing (pd_voltage)
  B5->>B6: K6 0 wrong levels at a 150 mV threshold (amp_out)
  B6->>B6: first edge (rx_started), 43 pairs (pair_sampled)
  B6->>B6: start byte found, "HI", 0 errors (message_decoded)
```

## F2: room light breaks the fixed threshold

```mermaid
sequenceDiagram
  participant AMB as Room light
  participant B4 as B4 Photodiode
  participant B5 as B5 LM358
  participant B6 as B6 RX script
  AMB->>B4: baseline 120 mV, flickering at 100 Hz (pd_voltage)
  B4->>B5: "dark" now sits close to the 150 mV threshold
  B5->>B6: 15 of 80 levels wrong (amp_out)
  B6->>B6: HIGH-HIGH pairs (invalid_symbol)
  B6->>B6: no start byte found (sync_lost)
  Note over B5: Fixed threshold, no AC coupling: the as-built receiver's weak point (FN14)
```

## F3: beam blocked

```mermaid
sequenceDiagram
  participant B1 as B1 TX script
  participant B3 as B3 Optical channel
  participant B6 as B6 RX script
  B1->>B3: pulses sent (tx_done)
  B3--xB6: nothing arrives (channel, blocked)
  B6->>B6: no rising edge at all (no_signal)
  Note over B1,B6: One-way link: the transmitter never learns the message was lost
```

## F4: adaptive threshold in the same room light

```mermaid
sequenceDiagram
  participant B3 as B3 Optical channel
  participant B5 as B5 LM358 (to-be)
  participant B6 as B6 RX script
  B3->>B5: same 120 mV baseline as F2 (channel)
  B5->>B5: threshold moves to 620 mV, halfway between dark and lit (amp_out)
  B5->>B6: 0 wrong levels
  B6->>B6: "HI", 0 errors (message_decoded)
```
