# 04 Flows

Each flow is a path through the blocks; a step is `B<n>.<step>` from that block's page. The **Proves it with** event is the log line that will show the flow happened if the scripts are rewritten with flow logging. **There is no flow log**: the original scripts were lost with the borrowed Pi (FN12), and the report and paper record no run data (FN1).

| ID | Flow | Steps | Proves it with | Trace |
|---|---|---|---|---|
| F1 | Send "HI" and decode it (main flow) | B1.1 → B1.2 → B1.3 → B1.4 → B2.1 → B3.1 → B4.1 → B5.1 → B6.1 → B6.2 → B6.3 → B6.4 | `message_decoded` | to record |
| F2 | Ambient light adds a false edge | B3.1 → B4.1 → B5.1 → B6.2 → B6.3 | `invalid_symbol` | to record |
| F3 | Beam blocked or out of range | B1.4 → B3.1 → B6.1 | `no_signal` | to record |

F1 is the main flow; F2 and F3 are error flows. The paper reports F1 working for "Hello World" up to 2 m and notes F2 under fluorescent light, but logs neither (paper §V).

## F1: send "HI"

```mermaid
sequenceDiagram
  participant B1 as B1 TX script
  participant B2 as B2 LED driver
  participant B3 as B3 Optical channel
  participant B4 as B4 Photodiode
  participant B5 as B5 LM358
  participant B6 as B6 RX script
  B1->>B1: "HI" to 16 bits, 32 half-bits (encoded)
  B1->>B2: K2 GPIO17 HL LH HL HL ...
  B2->>B3: K3 LEDs on/off
  B3->>B4: K4 light pulses
  B4->>B5: K5 analog voltage
  B5->>B6: K6 GPIO27 levels
  B6->>B6: first edge (rx_started)
  B6->>B6: 16 pairs to bits to "HI" (message_decoded)
```

## F2: ambient light adds a false edge

```mermaid
sequenceDiagram
  participant AMB as Room light
  participant B4 as B4 Photodiode
  participant B5 as B5 LM358
  participant B6 as B6 RX script
  AMB->>B4: 100 Hz fluorescent flicker on top of the pulses
  B4->>B5: noisy voltage
  B5->>B6: extra edge inside a half-bit
  B6->>B6: pair HIGH-HIGH, no mid-bit transition (invalid_symbol)
  Note over B6: Without a start pattern, one bad pair can shift every later byte (FN9)
```

## F3: beam blocked

```mermaid
sequenceDiagram
  participant B1 as B1 TX script
  participant B3 as B3 Optical channel
  participant B6 as B6 RX script
  B1->>B3: pulses sent (tx_done)
  B3--xB6: nothing arrives
  B6->>B6: no edge before the timeout (no_signal)
  Note over B1,B6: One-way link: the transmitter never learns the message was lost
```
