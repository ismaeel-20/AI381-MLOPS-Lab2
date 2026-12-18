# Churn API load test · 18 December 2026

The three-minute [k6 profile](../../loadtest/k6.js) sent POST requests to /predict through Envoy on port 8082. It targeted 20 virtual users after 30 seconds, 60 after a further two minutes, then zero over the final 30 seconds. The separate health preflight is excluded.

| Measurement | Observed | Criterion |
|---|---:|---|
| HTTP 200 checks | 27,038 of 27,038 | All passed |
| Average throughput | 150.14 requests/s | Descriptive |
| HTTP failure rate | 0.00% | Below 1% |
| Mean / median HTTP duration | 119.50 / 102.93 ms | Descriptive |
| HTTP p95 | 276.66 ms | Below 300 ms |
| Maximum HTTP duration | 2.79 s | Descriptive |

Both thresholds passed in the [k6 summary](k6.log) with [exit status 0](status.log). The p95 was 23.34 ms below the limit. The maximum shows that some requests still took much longer.

## Scaling

The [HPA events](hpa.log) confirm automatic rescaling to four and then six replicas. Selected [samples](scaling.log) use Amman local time. HPA readings and Deployment readiness can update at different times.

| Time | CPU relative to requests | HPA replicas | Deployment Ready |
|---|---:|---:|---:|
| 21:01:47 | 3% | 2 | 2/2 |
| 21:03:32 | 484% | 2 | 2/4 |
| 21:03:42 | 484% | 4 | 4/6 |
| 21:03:53 | 484% | 6 | 6/6 |
| 21:04:25 | 491% | 6 | 6/6 |

The HPA target was 60% of 100m CPU requested per pod. Its peak reported average of 491m was close to the 500m per-pod limit. The six-replica cap prevented further scaling. Repeating this test with higher traffic could exceed the latency objective.

## SLO observations

At the [post-test snapshot](slo.log), the five-minute availability ratio was 100% and estimated server p95 was 243.810 ms. Both alerts were inactive at that evaluation. A later terminal check showed 100% and 215.367 ms. These snapshots cannot establish the alert state throughout the run.

Prometheus estimates p95 from server-side histogram buckets over a rolling five-minute window. k6 measures client HTTP duration including sending, waiting and receiving across the three-minute test. Different windows, measurement points and histogram interpolation explain why these values can differ.
