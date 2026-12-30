# AI automation · Freelance portfolio

Three standalone workflow examples use synthetic requests. Each stops at a draft for a human reviewer. All messages and expected responses were written for this repository.

| Platform | Example | JSON |
| --- | --- | --- |
| n8n | Route a duplicate receipt to billing | [Manual trigger and HTTP request](workflows/n8n.json) |
| Make | Turn an intake message into a service brief | [Scenario blueprint](workflows/make.json) |
| Zapier | Prepare a follow-up for approval | [Manual setup specification](workflows/zapier.json) |

These are newly authored templates. They contain no client exports, credentials or destination addresses. The n8n and Make JSONs have not been tested in the hosted editors. The Zapier file documents the steps for manual setup. Bind authentication in the platform's credential manager before testing any HTTP module.

## Run locally

```sh
python3 workflow.py n8n
python3 workflow.py make
python3 workflow.py zapier
python3 preview.py
python3 -m unittest discover -v
```

Open the HTML files in `preview/` to inspect each example. Local runs use saved synthetic responses by default. The optional `--live` flag reads `OPENAI_API_KEY` from the environment, sends the fixture prompt to the OpenAI API and may incur charges. No outbound emails are sent.

## Failure handling

The [Python adapter](workflow.py) retries transient failures at most twice, waiting one and two seconds. It stops on invalid input. A separate webhook helper checks a timestamped HMAC-SHA256 signature over the unmodified request bytes within a five-minute window. This example signature format needs to match the sender. A production webhook also needs replay deduplication by event ID.

The [tests](test_workflow.py) cover tampered and stale events, retry limits, permanent errors and review-only output. Timing a synthetic API request would not establish a client's time savings, so no client efficiency claim is attached to these examples.
