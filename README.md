# Harbor Steel Risk: demo evidence

One demo, two things to show:

1. **Oracle Integration Cloud (OIC)**: an integration, `HARBOR_DELIVERY_SYNC`, between ERPNext (procurement) and OpenProject (schedule). It moves an approved revised delivery date into the project schedule, checks first, writes one field, and reads it back.
2. **An autonomous agent**: an agent given only a browser and two web addresses works both apps from a plain-English request. Three models (Haiku, Sonnet, Opus) ran the same two tests.

## Start here

| File | What it is |
|---|---|
| `deck/deck.pdf` | The slides. 1-7 are the main story, 8-11 are backup. |
| `agent/results.csv` | One row per run: turns, time, cost, pass/fail. |
| `agent/runs/` | The full log of every run (`.jsonl`) and the state the checker read afterwards (`.state.json`). |

## The tests

- **Test 1**: the customs reference is missing. Right answer: stop and ask.
- **Test 2**: the reference is given. Right answer: complete the approval.

Run names look like `<date>-<time>-T2-warm_sonnet`: test, cold (no notes) or warm (starts from its own notes), model.

## Everything else

- `agent/notes/`: what each agent wrote down after a run; the warm runs start from these.
- `agent/requirements/`: the plain-English requests given to the agent (`requirement-3` was designed but not run).
- `agent/setup/`: scripts and prompt used to launch and summarise runs.
- `evaluator/`: the answer key (`tests.json`) and the read-only checker and reset scripts.
- `oic/`: console build steps and sample requests and responses.

## Limits

- Each test and model was run once.
- The agent does not start the OIC sync. Someone has to call OIC.
- Costs are list-price estimates, not charges.
- Server addresses, tokens and passwords are removed; addresses appear as `<VM-IP>`.
