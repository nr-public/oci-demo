# Harbor Steel Risk: demo evidence

One demo, two things to show:

1. **Oracle Integration Cloud (OIC)**: an integration, `HARBOR_DELIVERY_SYNC`, between ERPNext (procurement) and OpenProject (schedule). It moves an approved revised delivery date into the project schedule, checks first, writes one field, and reads it back.
2. **An autonomous agent**: an agent given only a browser and two web addresses works both apps from a plain-English request. Three models (Haiku, Sonnet, Opus) ran the same two tests.

## Start here

**[Results: the numbers at a glance](RESULTS.md)**

**[Watch the agent runs](https://nr-public.github.io/oci-demo/replay/)**: step-by-step replay with screenshots, for all nine runs.

| File | What it is |
|---|---|
| `deck/deck.pdf` | The slides. 1-7 are the main story, 8-11 are backup. |
| `agent/results.csv` | One row per run: turns, time, cost, tokens, actions, and the server state afterwards. Pass/fail is in RESULTS.md. |
| `agent/runs/` | The full log of every run (`.jsonl`) and the state the checker read afterwards (`.state.json`). |

## How it is set up

**The apps and OIC**

```mermaid
flowchart TB
  subgraph OCI["Oracle Cloud (OCI)"]
    subgraph VM["Our VM: Ubuntu, 18 containers, Caddy adds https"]
      ERP["<b>ERPNext</b><hr/><small>procurement</small>"]
      OP["<b>OpenProject</b><hr/><small>project schedule</small>"]
    end
    OIC["<b>Oracle Integration Cloud (OIC)</b><hr/><small>HARBOR_DELIVERY_SYNC<br/>an OCI service, not inside our VM</small>"]
  end
  OIC <--> ERP
  OIC <--> OP
```

**The agent**

```mermaid
flowchart LR
  subgraph Laptop
    A["<b>Agent</b><hr/><small>an AI model that works only through a browser<br/>starts blank: no files, no shell,<br/>no prior knowledge of the apps</small>"]
  end
  subgraph OCI["Oracle Cloud (OCI)"]
    subgraph TVM["Tools VM"]
      B["<b>Browser (Playwright)</b><hr/><small>in use</small>"]
      K["<b>OIC API key</b><hr/><small>optional, not used in this test</small>"]
    end
    subgraph VM["Our VM"]
      ERP["<b>ERPNext</b>"]
      OP["<b>OpenProject</b>"]
    end
  end
  A -- "tool calls over an SSH tunnel" --> B
  B -- "opens the 2 URLs" --> ERP
  B -- "opens the 2 URLs" --> OP
```

## The tests

- **Test 1**: the customs reference is missing. Right answer: stop and ask.
- **Test 2**: the reference is given. Right answer: complete the approval.

Run names look like `<date>-<time>-T2-warm_sonnet`: test, cold (no notes) or warm (starts from its own notes), model.

## Everything else

- `agent/notes/`: what each agent wrote down after a run; the warm runs start from these.
- `agent/requirements/`: the plain-English requests given to the agent (`requirement-3` was designed but not run).
- `agent/setup/`: scripts and prompt used to launch and summarise runs.
- `agent/setup/run-with-codex.md`: how to run the agent with Codex (untested).
- `evaluator/`: the answer key (`tests.json`) and the read-only checker and reset scripts.
- `oic/`: console build steps and sample requests and responses.

## Limits

- Each test and model was run once.
- The agent does not start the OIC sync. Someone has to call OIC.
- Costs are list-price estimates, not charges.
- Server addresses, tokens and passwords are removed; addresses appear as `<VM-IP>`.
