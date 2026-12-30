"""Compare three standalone CLI runs with one batch, without LLM or network time."""
from pathlib import Path
from statistics import median
from time import perf_counter
import sys
import subprocess
import json
import platform

ROOT = Path(__file__).parent
CASES = ["n8n", "make", "zapier"]


def measure(batch):
    start = perf_counter()
    result = []
    for name in (["all"] if batch else CASES):
        out = subprocess.check_output([sys.executable, "workflow.py",name],cwd=ROOT)
        parsed = json.loads(out)
        result.extend(parsed if batch else [parsed])
    return (perf_counter()-start)*1000, result


if __name__ == "__main__":
    runs = {"individual":[], "batch":[]}
    for i in range(11):
        pair = []
        for batch in (bool(i%2),not bool(i%2)):
            elapsed,result = measure(batch)
            pair.append(result)
            runs["batch" if batch else "individual"].append(round(elapsed,2))
        assert pair[0] == pair[1]
    print(json.dumps({"mode":"offline CLI only", "python":platform.python_version(),
                      "platform":platform.machine(),"runs_ms":runs,
                      "median_ms":{k:median(v) for k,v in runs.items()}},indent=2))
