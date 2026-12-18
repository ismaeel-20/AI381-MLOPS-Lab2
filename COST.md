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
