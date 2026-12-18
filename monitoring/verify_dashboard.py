"""Send 100 predictions and check the four dashboard queries against local Prometheus."""

import csv
import json
import math
import time
from itertools import islice
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]


def requests():
    sample = json.loads((ROOT / "sample_request.json").read_text())
    yield sample
    with (ROOT / "data/churn_v1.csv").open() as source:
        for row in islice(csv.DictReader(source), 99):
            # Send only the API features, excluding the label and customer ID.
            yield {key: type(value)(row[key]) for key, value in sample.items()}


def panel_queries(dashboard):
    if "panels" in dashboard:
        for panel in dashboard["panels"]:
            yield panel["title"], panel["targets"][0]["expr"]
        return
    # Grafana 13 exports each panel as an element in the v2 dashboard spec.
    for element in dashboard["spec"]["elements"].values():
        if element["kind"] == "Panel":
            panel = element["spec"]
            target = panel["data"]["spec"]["queries"][0]["spec"]["query"]
            yield panel["title"], target["spec"]["expr"]


def main():
    dashboard = json.loads((ROOT / "monitoring/dashboard.json").read_text())
    scores = []
    for customer in requests():
        req = Request("http://127.0.0.1:8082/predict", data=json.dumps(customer).encode(),
                      headers={"Content-Type": "application/json"})
        with urlopen(req, timeout=5) as response:
            score = json.load(response)["churn_probability"]
            if response.status != 200 or not 0 <= score <= 1:
                raise SystemExit("Invalid prediction response")
            scores.append(score)
        time.sleep(0.2)
    print(f"{len(scores)} successful predictions, range {min(scores)} to {max(scores)}")
    print("Waiting 20 seconds for the next Prometheus scrape...")
    time.sleep(20)
    for title, expression in panel_queries(dashboard):
        query = urlencode({"query": expression})
        with urlopen("http://127.0.0.1:9090/api/v1/query?" + query, timeout=10) as response:
            rows = json.load(response)["data"]["result"]
        print(title)
        if not rows:
            print("  NO DATA")
        for row in rows:
            value = float(row["value"][1])
            label = row["metric"].get("le")
            prefix = f"le={label}: " if label else ""
            print(" ", prefix, f"{value:.6g}" if math.isfinite(value) else "NO FINITE VALUE")


if __name__ == "__main__":
    main()
