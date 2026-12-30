# AI automation · Freelance portfolio

Three standalone workflow examples use synthetic requests. Each stops at a draft for a human reviewer. All messages and expected responses were written for this repository.

## Workflow

![Freelance automation workflow](workflow.svg)

The standalone adapter retries transient failures twice. It never automatically emails the resulting draft.


| Platform | Example | JSON |
| --- | --- | --- |
| n8n | Route a duplicate receipt to billing | [Manual trigger and HTTP request](workflows/n8n.json) |
| Make | Turn an intake message into a service brief | [Scenario blueprint](workflows/make.json) |
| Zapier | Prepare a follow-up for approval | [Manual setup specification](workflows/zapier.json) |

These are newly authored templates. They contain no client exports, credentials or destination addresses. The n8n and Make JSONs have not been tested in the hosted editors. The Zapier file documents the steps for manual setup. Bind authentication in the platform's credential manager before testing any HTTP module.

## Screenshots of the offline demo

These are browser captures of the [local review screens](preview.py) with synthetic inputs. Each screen follows one request from input through draft.

![Support routing](screens/n8n.png)
![Service briefing](screens/make.png)
![Follow-up for review](screens/zapier.png)

## Run locally

```sh
python3 workflow.py n8n
python3 workflow.py make
python3 workflow.py zapier
python3 workflow.py all
python3 preview.py
python3 -m unittest discover -v
```

Open the HTML files in `preview/` to inspect each example. Local runs use saved synthetic responses by default. The optional `--live` flag reads `OPENAI_API_KEY` from the environment, sends the fixture prompt to the OpenAI API and may incur charges. No outbound emails are sent.

## Failure handling

The [Python adapter](workflow.py) retries transient failures at most twice, waiting one and two seconds. It stops on invalid input. A separate webhook helper checks a timestamped HMAC-SHA256 signature over the unmodified request bytes within a five-minute window. This example signature format needs to match the sender. A production webhook also needs replay deduplication by event ID.

The [tests](test_workflow.py) cover tampered and stale events, retry limits, permanent errors and review-only output. Timing a synthetic API request would not establish a client's time savings, so no client efficiency claim is attached to these examples.

## Timing the offline batch

Running all three previews in one process reduced median wall time from **229.8 ms to 66.9 ms** across 11 paired runs. The benchmark alternates run order and checks that all three outputs match. It measures Python startup and local processing only. Human time and LLM latency are outside the measurement.

Run `python3 benchmark.py` to repeat it. [Raw timings](benchmark.json)
