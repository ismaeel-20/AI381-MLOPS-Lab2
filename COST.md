# Monthly cost of serving churn predictions

Estimate in USD for East US 2, 730 hours, Linux pay-as-you-go, checked 18 December 2026. This estimate uses published rates. Reprice in the [Azure calculator](https://azure.microsoft.com/en-us/pricing/calculator/) before provisioning.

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

With minimum replicas set to zero, assume 30 aggregate replica-hours including startup and cooldown at 0.5 vCPU and 1 GiB per replica. That consumes 54,000 vCPU-seconds, 108,000 GiB-seconds and 100,000 requests, below the respective 180,000, 360,000 and 2 million monthly grants. More traffic, longer cooldowns or shared grants can change the result.

Container Apps fits intermittent demonstrations because compute can stop between sessions. A cold start could break the 300 ms latency target, so measure first-request latency before choosing zero warm replicas. AKS keeps two replicas warm and supports our Argo CD and Gateway API configuration, which can justify the fixed cost for sustained traffic or a shared cluster.
