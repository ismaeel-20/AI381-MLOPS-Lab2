"""Display the live rules and measurements for the churn SLO."""
import json
import math
from urllib.parse import urlencode
from urllib.request import urlopen


def fetch(endpoint, **params):
    url = "http://127.0.0.1:9090/api/v1/" + endpoint + "?" + urlencode(params)
    with urlopen(url, timeout=10) as response:
        return json.load(response)["data"]


def main():
    groups = [g for g in fetch("rules")["groups"] if g["name"] == "churn-api-slo"]
    if len(groups) != 1:
        raise SystemExit(f"Found {len(groups)} churn-api-slo groups. Expected one.")
    alerts = {"ChurnApiAvailabilitySLOBreach", "ChurnApiLatencySLOBreach"}
    for rule in groups[0]["rules"]:
        print(rule["name"], rule["health"], rule.get("state", ""), rule.get("lastError", ""))
        # Prometheus /api/v1/rules uses "alerting" for alert rules.
        if rule["type"] in {"alerting", "alert"}:
            alerts.discard(rule["name"])
        if rule["health"] != "ok":
            raise SystemExit("Rule evaluation is not healthy. Check again after the next evaluation.")
    if alerts:
        raise SystemExit(f"Missing alerts: {sorted(alerts)}")
    for name, factor, unit in [
        ("churn:availability:ratio_5m", 100, "%"),
        ("churn:latency_p95:5m", 1000, "ms"),
    ]:
        rows = fetch("query", query=name)["result"]
        if len(rows) == 1 and math.isfinite(value := float(rows[0]["value"][1])):
            print(f"{name} = {value * factor:.3f} {unit}")
        else:
            print(name, "no finite measurement yet. Check traffic and scrape timing.")


if __name__ == "__main__":
    main()
