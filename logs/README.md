# logs/

**No flow log yet.** The transmitter and receiver scripts are still on the team's Raspberry Pi (finding FN12), and the report and paper record no run data (FN1).

When the scripts are in `src/`:

1. Add `src/flowlog.py` calls at each step that [04-flows.md](../docs/04-flows.md) names (`tx_started`, `encoded`, `tx_done` in B1; `rx_started`, `invalid_symbol`, `no_signal`, `message_decoded` in B6).
2. Run F1 (send "HI"), F2 (shine a lamp or wave a hand across the beam) and F3 (block the beam).
3. Copy `logs/flow.jsonl` to `logs/flow.sample.jsonl`, cut it to 20-60 lines, and commit it.

Never commit `logs/flow.jsonl` itself.
