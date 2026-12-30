"""Offline workflow runner. Network access requires an explicit --live flag."""
import argparse
import hashlib
import hmac
import json
import os
from pathlib import Path
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).parent


def verify(raw, timestamp, signature, secret, now):
    if not secret or abs(now - int(timestamp)) > 300:
        raise ValueError("missing signing key or stale request")
    signed = str(timestamp).encode() + b"." + raw
    expected = hmac.new(secret, signed, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, signature):
        raise ValueError("signature mismatch")
    return json.loads(raw)


def retry(call, wait=time.sleep):
    for attempt in range(3):
        try:
            return call()
        except HTTPError as err:
            if err.code not in (408,429,500,502,503,504) or attempt == 2:
                raise
        except (TimeoutError, URLError):
            if attempt == 2:
                raise
        wait(2 ** attempt)


def call_api(body):
    request = Request("https://api.openai.com/v1/chat/completions",
                      data=json.dumps(body).encode(),
                      headers={"Content-Type":"application/json",
                               "Authorization":"Bearer "+os.environ["OPENAI_API_KEY"]})
    with urlopen(request, timeout=15) as response:
        return json.load(response)["choices"][0]["message"]["content"]


def execute(name, live=False):
    demo = json.loads((ROOT/"cases.json").read_text())[name]
    body = demo["request"]
    result = retry(lambda: call_api(body)) if live else demo["example_output"]
    if not isinstance(result,str) or not result.strip() or len(result)>2000:
        raise ValueError("review unexpected output before proceeding")
    return {"platform":name, "mode":"live" if live else "fixture",
            "status":"awaiting_review", "draft":result}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("platform", choices=["n8n","make","zapier","all"])
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args()
    if args.platform == "all":
        if args.live:
            parser.error("batch preview is offline only")
        print(json.dumps([execute(name) for name in ("n8n","make","zapier")],indent=2))
    else:
        print(json.dumps(execute(args.platform,args.live),indent=2))
