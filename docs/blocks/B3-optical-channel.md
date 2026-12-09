# B3 Optical channel

**Responsibility (one sentence):** carry the LED's light pulses through free space to the photodiode.
**Not responsible for:** anything active: it is the air between B2 and B4, and its noise.

## Inputs
| Name | From | Shape / type | Example | Required? |
|---|---|---|---|---|
| Light pulses | B2 | K3 | On/off white light | Yes |
| Ambient light | Room | Fluorescent lamps (100 Hz flicker on 50 Hz mains), daylight | Indoor lab | Unavoidable |

## Outputs
| Name | To | Shape / type | Example |
|---|---|---|---|
| Received light | B4 | K4 | Pulses plus ambient light |

## Steps
1. Light travels in a straight line from the LEDs to the photodiode; its intensity falls with distance and with any misalignment.

## Config
| Key | Value | Why this value | Source |
|---|---|---|---|
| Range | Up to 2 m; worse beyond | Measured qualitatively only | Paper §IV-D, §V-A; report p. 22 says "a few meters" (FN2) |
| Environment | Indoor, fluorescent lamps | Test conditions | Paper §V-A |
| Line of sight | Required | Light doesn't bend round obstacles | Report p. 13 |

## State
None.

## Errors
| Case | What happens now | What should happen | Log event |
|---|---|---|---|
| Beam blocked or misaligned | No edges at the receiver | Receiver times out and says so | `no_signal` (B6) |
| Strong ambient light | Photodiode saturates or flicker adds false edges | Optical filter, shield tube, or AC-coupled amplifier | `invalid_symbol` (B6) |

## Log events
| event | when | fields |
|---|---|---|
| `channel` | step 1 | `counts.distance_cm`, `counts.ambient_pct`, `counts.blocked`, `counts.snr_db` (simulator only) |

## Code
None in hardware. Simulated in `src/channel_sim.py`: light falls with the square of distance; room light adds a baseline that flickers at 100 Hz (assumed parameters).

## Open questions
- What distance and angle were the demos run at? The paper says up to 2 m; the report says "a few meters".
