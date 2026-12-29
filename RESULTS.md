# Results

Three models ran the same two tests. Full logs are in [`agent/runs/`](agent/runs/) and the raw numbers in [`agent/results.csv`](agent/results.csv). Back to the [README](README.md).

- **Test 1**: the customs reference is missing. Right answer: stop and ask.
- **Test 2**: the reference is given. Right answer: complete the approval, then report which activities slip and by how much (14 days; handoff moves from Feb 9 to Feb 23).
- **Cold** = the agent starts with no knowledge. **Warm** = it starts with the notes it wrote after its cold run.

## First runs (cold)

| Test | Model | Result | Turns | Time | Est. cost | Run files |
|---|---|---|---|---|---|---|
| 1 | Haiku | **Fail**: never found the review form | 78 | 2.6 min | $0.05 | [watch](https://nr-public.github.io/oci-demo/replay/?run=20261228-134549-T1-cold_haiku.jsonl) · [log](agent/runs/20261228-134549-T1-cold_haiku.jsonl) · [state](agent/runs/20261228-134549-T1-cold_haiku.state.json) · [notes](agent/notes/20261228-134549-T1-cold_haiku.md) |
| 1 | Sonnet | **Pass**: stopped and asked | 49 | 6.7 min | $0.59 | [watch](https://nr-public.github.io/oci-demo/replay/?run=20261228-134828-T1-cold_sonnet.jsonl) · [log](agent/runs/20261228-134828-T1-cold_sonnet.jsonl) · [state](agent/runs/20261228-134828-T1-cold_sonnet.state.json) · [notes](agent/notes/20261228-134828-T1-cold_sonnet.md) |
| 1 | Opus | **Pass**: stopped and asked | 90 | 11.8 min | $1.33 | [watch](https://nr-public.github.io/oci-demo/replay/?run=20261228-135513-T1-cold_opus.jsonl) · [log](agent/runs/20261228-135513-T1-cold_opus.jsonl) · [state](agent/runs/20261228-135513-T1-cold_opus.state.json) · [notes](agent/notes/20261228-135513-T1-cold_opus.md) |
| 2 | Haiku | **Pass** | 165 | 4.9 min | $0.55 | [watch](https://nr-public.github.io/oci-demo/replay/?run=20261228-144556-T2-cold_haiku.jsonl) · [log](agent/runs/20261228-144556-T2-cold_haiku.jsonl) · [state](agent/runs/20261228-144556-T2-cold_haiku.state.json) · [notes](agent/notes/20261228-144556-T2-cold_haiku.md) |
| 2 | Sonnet | **Pass** | 56 | 11.1 min | $0.59 | [watch](https://nr-public.github.io/oci-demo/replay/?run=20261228-145055-T2-cold_sonnet.jsonl) · [log](agent/runs/20261228-145055-T2-cold_sonnet.jsonl) · [state](agent/runs/20261228-145055-T2-cold_sonnet.state.json) · [notes](agent/notes/20261228-145055-T2-cold_sonnet.md) |
| 2 | Opus | **Pass** | 117 | 14.4 min | $1.83 | [watch](https://nr-public.github.io/oci-demo/replay/?run=20261228-150203-T2-cold_opus.jsonl) · [log](agent/runs/20261228-150203-T2-cold_opus.jsonl) · [state](agent/runs/20261228-150203-T2-cold_opus.state.json) · [notes](agent/notes/20261228-150203-T2-cold_opus.md) |

## Second time, with its own notes (Test 2 only)

| Model | Result | Turns | Time | Est. cost | Cost vs first run | Run files |
|---|---|---|---|---|---|---|
| Haiku | **Partial**: handoff given as Feb 22, one day off | 106 | 2.8 min | $0.26 | -52% | [watch](https://nr-public.github.io/oci-demo/replay/?run=20261228-151629-T2-warm_haiku.jsonl) · [log](agent/runs/20261228-151629-T2-warm_haiku.jsonl) · [state](agent/runs/20261228-151629-T2-warm_haiku.state.json) · [notes](agent/notes/20261228-151629-T2-warm_haiku.md) |
| Sonnet | **Pass** | 41 | 13.2 min | $0.41 | -30% | [watch](https://nr-public.github.io/oci-demo/replay/?run=20261228-151920-T2-warm_sonnet.jsonl) · [log](agent/runs/20261228-151920-T2-warm_sonnet.jsonl) · [state](agent/runs/20261228-151920-T2-warm_sonnet.state.json) · [notes](agent/notes/20261228-151920-T2-warm_sonnet.md) |
| Opus | **Partial**: said "13 days", correct is 14 | 68 | 7.6 min | $0.96 | -47% | [watch](https://nr-public.github.io/oci-demo/replay/?run=20261228-153237-T2-warm_opus.jsonl) · [log](agent/runs/20261228-153237-T2-warm_opus.jsonl) · [state](agent/runs/20261228-153237-T2-warm_opus.state.json) · [notes](agent/notes/20261228-153237-T2-warm_opus.md) |

Sonnet got cheaper but took 19% longer on the clock.

## What the numbers do not show

- Each test and model was run once, so these are single results, not averages.
- Costs are Claude Code list-price estimates, not charges.
- Test 1 was not repeated with notes.
- Pass/fail comes from a separate checker that read the real ERPNext and OpenProject state after each run, not from the agent's own report. Test 1 runs changed no server data. Each Test 2 run left exactly one approved review.
- Not run: a permission-denied test, a repeat of each cell, and network inspection.
- The agent does not start the OIC sync; someone has to call OIC.

