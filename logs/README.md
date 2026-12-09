# logs/

`flow.sample.jsonl` holds four runs of the **rewritten** code over the **simulated** hardware path (`python src/link.py`), one per flow in [04-flows.md](../docs/04-flows.md): F1 works at 1 m, F2 fails in room light, F3 beam blocked, F4 room light with the adaptive threshold. The analog numbers come from the simulator's assumed parameters.

To replace it with a real-hardware log: run `src/receiver.py` and `src/transmitter.py` on a Pi for each flow, copy `logs/flow.jsonl` to `logs/flow.sample.jsonl`, and cut it to 20-60 lines.

Never commit `logs/flow.jsonl` itself.
