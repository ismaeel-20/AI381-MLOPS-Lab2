#!/usr/bin/env bash
# Run from WSL with Envoy on localhost:8082 and Prometheus on localhost:9090.
set -euo pipefail
cd "$(dirname "$0")/.."
[[ $(kubectl config current-context) == minikube ]] || { echo "Expected minikube"; exit 1; }
curl -fsS --max-time 5 http://127.0.0.1:8082/health
echo
python3 monitoring/check_slo.py
if command -v k6 >/dev/null; then
  runner=(k6 run --quiet -e URL=http://127.0.0.1:8082 -)
else
  runner=(docker run --rm -i -e URL=http://host.docker.internal:8082 grafana/k6 run --quiet -)
fi
# Verify the route from the actual load generator before starting the timed run.
"${runner[@]}" <<'JS'
import http from "k6/http";
export const options = { thresholds: { http_req_failed: ["rate<0.01"] } };
export default function () {
  http.get(__ENV.URL + "/health", {timeout: "5s"});
}
JS
out="reports/load-$(date +%Y%m%d-%H%M%S)"
mkdir -p "$out"
echo "Saving evidence to $out"
snapshot() {
  date -Is
  kubectl -n churn get hpa churn-api
  kubectl -n churn get deployment churn-api
  kubectl -n churn top pods -l app=churn-api || echo "Pod metrics unavailable"
}
snapshot | tee "$out/scaling.log"
"${runner[@]}" < loadtest/k6.js > "$out/k6.log" 2>&1 &
pid=$!
trap 'kill "$pid" 2>/dev/null || true' EXIT
while kill -0 "$pid" 2>/dev/null; do
  sleep 10
  snapshot | tee -a "$out/scaling.log"
done
status=0
wait "$pid" || status=$?
trap - EXIT
cat "$out/k6.log"
echo "k6 exit status: $status" | tee "$out/status.log"
kubectl -n churn describe hpa churn-api | tee "$out/hpa.log"
python3 monitoring/check_slo.py | tee "$out/slo.log"
echo "Evidence: $out"
exit "$status"
