# Monthly cost of serving churn predictions

I verified the monthly estimates in the [Microsoft Azure Pricing Calculator](https://azure.microsoft.com/en-us/pricing/calculator/). For this workload, the AKS deployment totals **$319.02 per month** including load balancing and monitoring. Container Apps Consumption totals **$0.00 per month** with the available free grants. Prices are in USD for East US 2 using Linux pay-as-you-go rates and a 730-hour month.

Use two four-vCPU nodes to meet the [AKS system pool minimum](https://learn.microsoft.com/en-us/azure/aks/use-system-pools). For this lab, the API and monitoring workloads share the system pool.

Assume a lab with 100,000 requests per month, 1 GB through an internal regional load balancer, and 1 GB of Analytics Logs per month. Assume all monthly free grants are available. Both options use private access. Exclude internet egress, taxes, registry, VNet integration extras, paid alerts and dedicated managed Grafana. Run Prometheus and Grafana on the AKS nodes with temporary storage for this lab.

| Monthly item | AKS | Container Apps Consumption |
|---|---:|---:|
| [AKS Free control plane](https://azure.microsoft.com/en-us/pricing/details/kubernetes-service/) without SLA | $0.00 | — |
| Two [D4ads v5 Linux nodes](https://azurehub.org/tools/vm-pricing/Standard_D4ads_v5/) with ephemeral OS disks, 2 × 730 × $0.206 | $300.76 | — |
| [Standard Load Balancer](https://azure.microsoft.com/en-us/pricing/details/load-balancer/), first five rules, 730 × $0.025 + 1 × $0.005 ([rate reference](https://learn.microsoft.com/en-us/answers/questions/2103312/any-costs-to-a-standard-load-balancer-if-the-vms-a)) | $18.26 | Included ingress |
| [Azure Monitor](https://azure.microsoft.com/en-us/pricing/details/monitor/), 1 GB within first 5 GB per billing account | $0.00 | $0.00 |
| [Container Apps](https://azure.microsoft.com/en-us/pricing/details/container-apps/), compute and requests within grants | — | $0.00 |
| **Estimated monthly total** | **$319.02** | **$0.00** |

## Container Apps usage assumptions

**Calculator result.** The request-based estimate was $0.00 for 100,000 monthly requests, 0.5 vCPU and 1 GiB per replica, with minimum replicas disabled so the service can scale to zero. Request count alone does not determine how long replicas run.

**Separate conservative check.** I assumed 30 aggregate replica-hours across all replicas, including startup and cooldown, and counted every second as active. The 30 hours are a planning assumption independent of the calculator result.

| Resource | Assumed monthly usage | [Monthly free grant](https://azure.microsoft.com/en-us/pricing/details/container-apps/) |
|---|---:|---:|
| CPU | 30 × 3,600 × 0.5 = 54,000 vCPU-seconds | 180,000 vCPU-seconds |
| Memory | 30 × 3,600 × 1 = 108,000 GiB-seconds | 360,000 GiB-seconds |
| Requests | 100,000 | 2,000,000 |

All three quantities fit within the grants, so this scenario also estimates $0.00. Longer running times, more traffic or other apps consuming the grants could increase the bill.

## Choosing a platform

Container Apps fits intermittent demonstrations because compute can stop between sessions. A cold start could break the 300 ms latency target, so measure first-request latency before choosing zero warm replicas. AKS keeps two replicas warm and supports our Argo CD and Gateway API configuration, which can justify the fixed cost for sustained traffic or a shared cluster.

## Lab 6

### Qwen 2.5 3B · Option B · 25 December 2026

Both runs used the same prompt, two Ollama slots, temperature zero, one warm-up and four streaming requests at each concurrency, capped at 48 generated tokens per request. The laptop gateway used CPU after Qwen 3 4B stalled during warm-up on the 4 GB GTX 1650 with CPU offload. The [Actions image](https://github.com/ismaeel-20/AI381-MLOPS-Lab2/actions/runs/51835301039) ran locally with [2 vCPUs and 4 GiB](reports/lab6/limits.txt). No Azure resources were provisioned for this run.

| Server | Concurrent requests | Median TTFT (s) | Worst TTFT (s) | Total output tokens/s | USD per million output tokens |
|---|---:|---:|---:|---:|---:|
| [Laptop CPU](reports/lab6/laptop.txt) | 1 | 0.12 | 0.14 | 9.7 | — |
| Laptop CPU | 4 | 3.30 | 6.46 | 14.6 | — |
| [Cloud size](reports/lab6/cloud.txt) | 1 | 0.31 | 0.31 | 3.2 | $18.60 |
| Cloud size | 4 | 10.05 | 19.69 | 5.0 | $12.00 |

The LMS Part 2 example sets Azure Container Apps active compute at **$0.216/hour** for this size. The benchmark uses unrounded throughput in `0.216 × 1,000,000 / (tokens per second × 3,600)`. The displayed rates are rounded to one decimal place. Laptop electricity and hardware depreciation were not measured. These are short, repeated-prompt trials, so the results include prompt caching and do not estimate a production SLA.

At four simultaneous requests the two slots increase total throughput but queue work. The lower projected cost per token comes with a 10.05-second median first-token delay. At low utilization, a hosted API is cheaper whenever the bill for actual input and output tokens stays below the cost of keeping the server running.

[Cold start](reports/lab6/cold.txt) excludes the image pull. Port 8003 listed the model in 1.16 seconds but took 9.65 seconds from container launch to the first complete short answer. Scale-to-zero can save idle compute at the expense of this initial delay. The local Option B container itself does not autoscale.

[Exact image digest](reports/lab6/digest.txt) · [Endpoint response](reports/lab6/cloud-models.json) · [Reproduction and evaluation](LAB6.md)
