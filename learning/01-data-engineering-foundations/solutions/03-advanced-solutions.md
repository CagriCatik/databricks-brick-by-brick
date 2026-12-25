# Advanced Solutions — Chapter 01: Data Engineering Foundations

______________________________________________________________________

## Solution 3.1: Unified Lakehouse Dual-SLA Streaming and Reconciliation Pattern

### Complete Working Python Implementation (`LOCAL_PYTHON`)

```python
from __future__ import annotations

from dataclasses import dataclass
from statistics import mean


@dataclass(frozen=True)
class SensorEvent:
    event_id: str
    machine_id: str
    event_time_s: int
    ingest_time_s: int
    fault_flag: int


def run_dual_sla_pipeline(
    events: list[SensorEvent],
    *,
    trigger_interval_s: int = 15,
    watermark_delay_s: int = 120,
) -> dict[str, object]:
    """Unified Lakehouse pattern: calibrated live stream + late side-output + idempotent MERGE."""
    max_ingest = max(e.ingest_time_s for e in events)
    max_event_time_seen = 0

    provisional_live: dict[str, SensorEvent] = {}
    late_side_output: dict[str, SensorEvent] = {}
    latencies: list[int] = []
    processed_ids: set[str] = set()

    tick = trigger_interval_s
    while tick <= max_ingest + trigger_interval_s:
        micro_batch = [
            e for e in events
            if e.event_id not in processed_ids and e.ingest_time_s <= tick
        ]
        watermark = max(0, max_event_time_seen - watermark_delay_s)

        for e in micro_batch:
            processed_ids.add(e.event_id)
            if e.event_time_s < watermark:
                # Route to late side-output instead of silently discarding
                late_side_output[e.event_id] = e
            else:
                provisional_live[e.event_id] = e
                latencies.append(tick - e.event_time_s)
            if e.event_time_s > max_event_time_seen:
                max_event_time_seen = e.event_time_s
        tick += trigger_interval_s

    # Conservation check against unique input event_ids
    unique_input_ids = {e.event_id for e in events}
    assert len(provisional_live) + len(late_side_output) == len(unique_input_ids)

    # Idempotent Delta-style MERGE into authoritative shift Gold table (keyed by event_id)
    reconciled_gold: dict[str, SensorEvent] = {}
    for source_map in (provisional_live, late_side_output):
        for event_id, event in source_map.items():
            reconciled_gold[event_id] = event  # Upsert on event_id

    # Simulate duplicate replay of EVT-09 to verify idempotency
    for e in late_side_output.values():
        reconciled_gold[e.event_id] = e

    return {
        "provisional_count": len(provisional_live),
        "provisional_faults": sum(e.fault_flag for e in provisional_live.values()),
        "provisional_avg_latency_s": round(mean(latencies), 1),
        "late_side_output_ids": sorted(late_side_output.keys()),
        "reconciled_count": len(reconciled_gold),
        "reconciled_faults": sum(e.fault_flag for e in reconciled_gold.values()),
    }
```

### Observed Output & Verification

- **Provisional Live Alert Table (`gold.live_line_status`):** `9/10` events captured, `7/8` faults alerted, average visibility latency `33.3s` (`< 40s` target), `1` late event (`['EVT-09']`) preserved in `late_side_output` (zero silent drops).
- **Reconciled Shift Table (`gold.shift_oee_reconciled`):** `10/10` unique events, `8/8` ground-truth faults, `0` duplicates even after double replay of `EVT-09`.

### Why Arbitrarily Large Watermarks Are an Anti-Pattern

Setting a 10-minute or 2-hour watermark on a stateful Structured Streaming aggregation forces Spark's RocksDB/memory state store to retain every open window key until the watermark passes, causing:

1. Unbounded state-store memory and checkpoint I/O growth.
1. Delayed emission in `append` output mode (windows cannot finalise until the watermark expires).
1. Slow checkpoint recovery after executor restarts.

### Explicit Data Product SLA Wording

- **`gold.live_line_status` (Operational):** *"Provisional near-real-time machine alert stream (freshness `< 45s`, 120s event-time watermark). Events delayed beyond 120s due to extended shop-floor outages are excluded from live view and reconciled at shift close."*
- **`gold.shift_oee_reconciled` (Regulatory / Finance):** *"Authoritative reconciled shift OEE and fault totals (freshness: shift close + 30 minutes), incorporating all late-arriving buffered PLC events via idempotent Delta `MERGE` from immutable `bronze.plc_events`."*

______________________________________________________________________

## Solution 3.2: Multi-Domain Data Mesh Topology and Unity Catalog Governance Design

### 1. Federated Data Mesh Topology on Azure Databricks

```mermaid
flowchart TB
    ACC["Databricks Account (Entra ID SCIM Sync, Billing)"] --> META["Regional Unity Catalog Metastore (Federated Governance, Lineage, Audit)"]
    META --> WDEV["Workspace: dev"]
    META --> WSTG["Workspace: test / staging"]
    META --> WPRD["Workspace: prod"]

    WPRD --> C1["Catalog: telemetry_prod (Owner: grp-telemetry-eng)"]
    WPRD --> C2["Catalog: testauto_prod (Owner: grp-testauto-eng)"]
    WPRD --> C3["Catalog: billing_prod (Owner: grp-billing-eng)"]

    C1 -. "SELECT on gold.fleet_trip_mileage" .-> C3
    C1 -. "SELECT on gold.vehicle_thermal_kpis" .-> C2
```

### 2. Domain Governance Matrix

| Domain                      | Unity Catalog Catalog | Owner Group (Entra ID)   | Internal Schemas (Private to Domain)                     | Published Gold Data Product (Cross-Domain `SELECT`)                  | PII / Security Controls                                                                                                                        |
| --------------------------- | --------------------- | ------------------------ | -------------------------------------------------------- | -------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------- |
| **Vehicle Telemetry**       | `telemetry_prod`      | `grp-telemetry-data-eng` | `landing` (Volume), `bronze`, `silver`, `quarantine`     | `gold.fleet_trip_mileage`, `gold.vehicle_thermal_kpis`               | Pseudonymous `vin` tagged (`pii_pseudonymous`), row filter by fleet region, GDPR delete SLA 30 days.                                           |
| **Vehicle Test Automation** | `testauto_prod`       | `grp-testauto-data-eng`  | `landing` (XML Volume), `bronze`, `silver`, `quarantine` | `gold.ecu_release_readiness`, `gold.flaky_test_trends`               | No direct PII; IP-classified firmware build access scoped to engineering groups.                                                               |
| **Financial Fleet Billing** | `billing_prod`        | `grp-billing-data-eng`   | `landing` (Volume), `bronze`, `silver`, `quarantine`     | `gold.monthly_fleet_revenue` (masked), `gold.invoice_reconciliation` | Direct PII (`email`, `billing_address`) protected by Unity Catalog dynamic column masks; unmasked view restricted to `grp-finance-compliance`. |

### 3. Platform Team versus Domain Team Responsibility Split (RACI)

| Capability                                                                                                | Central Self-Serve Platform Team  | Autonomous Domain Engineering Teams              |
| --------------------------------------------------------------------------------------------------------- | --------------------------------- | ------------------------------------------------ |
| Azure landing zone, VNets, Private Endpoints, ADLS Access Connectors, Terraform modules                   | **Responsible & Accountable**     | Informed                                         |
| Unity Catalog Metastore, PII tag taxonomy, Compute Policies, `system.billing.usage` FinOps guardrails     | **Responsible & Accountable**     | Consulted                                        |
| Declarative Automation Bundles templates & CI/CD contract-linting workflows                               | **Responsible** (build templates) | **Responsible** (adopt and run for domain repos) |
| Domain ingestion, Silver cleansing, Quarantine triage, Gold Data Products, Data Contracts, freshness SLOs | Consulted                         | **Responsible & Accountable**                    |
| Cross-domain breaking-change coordination using `system.access.table_lineage`                             | Provides automated tooling        | **Responsible** (producer notifies consumers)    |

### Extension: When Financial Fleet Billing *Would* Justify a Separate Workspace

A separate Azure Databricks workspace for `billing_prod` is justified only if strict regulatory, legal, or network-segmentation mandates require isolated Azure subscription billing, separate customer-managed encryption keys (CMK) at the workspace storage root, or dedicated VNet/firewall isolation from engineering teams — whilst still attaching to the same regional Unity Catalog Metastore with **catalog-workspace bindings** so federated governance and zero-copy Gold sharing remain intact.

______________________________________________________________________

## Solution 3.3: Single-Server versus Azure Databricks Architecture Review

### 1. Multi-Criteria Comparison and Decision Matrix

| Criterion                   | Proposal A (Regional Test-Bench: 12 GB/yr, 4 engineers)                                        | Proposal B (Connected-Fleet: 18 TB/yr, 4 domains, 165 users)                                      |
| --------------------------- | ---------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------- |
| **Active Data Volume**      | 12 GB/year — fits effortlessly in memory/NVMe on one workstation or small VM.                  | 18 TB/year growing continuously — exceeds practical single-node analytical capacity.              |
| **Latency & Overhead**      | Weekly batch; Databricks cluster cold-start (2–5 min) + Terraform/UC setup adds pure friction. | Distributed Spark + Photon + Liquid Clustering directly slashes multi-terabyte scan times.        |
| **Workload Diversity**      | Single workload (weekly CSV -> Python/SQL analysis).                                           | Unified streaming telemetry + unstructured HIL XML (Volumes) + Power BI DirectQuery + ML models.  |
| **Governance & Compliance** | 4 internal engineers, zero PII, zero audit lineage mandate.                                    | GDPR VIN masking, safety-audit column lineage, cross-domain RBAC -> **Unity Catalog** essential.  |
| **Total Cost & Ops Burden** | High fixed platform overhead for tiny analytical value.                                        | Shared platform cost amortised across 4 domains and 165 users with FinOps attribution.            |
| **Verdict**                 | **REJECT Databricks.** Use a single-server analytical stack.                                   | **APPROVE WITH MODIFICATIONS.** Reject always-on all-purpose clusters; separate workload compute. |

### 2. Recommended Stack for Proposal A (Single-Server)

- **Engine & Storage:** **DuckDB** querying compressed local/Blob **Parquet** files, versioned SQL/Python scripts in Git, automated `pytest` contract assertions on the weekly CSV drops.
- **Benefits:** Sub-second startup, zero DBU spend, zero cloud VNet/metastore administration, trivial local reproducibility.
- **Graduation Triggers to Shared Databricks Workspace:** Revisit only if data exceeds ~200–500 GB/year, external teams/BI dashboards need governed concurrent access, streaming telemetry is added, or regulatory lineage/PII controls become mandatory.

### 3. Modified Compute Architecture for Proposal B (Azure Databricks)

Replace the proposed always-on all-purpose clusters (expensive per DBU, idle waste, noisy-neighbour risk) with purpose-built compute:

- **Ingestion & Medallion Transformations:** **Lakeflow Jobs** and **Lakeflow Declarative Pipelines** running on ephemeral **serverless job compute** (or autoscaling classic job compute terminating immediately on completion) pinned to **DBR 16.4 LTS** or **17.3 LTS**.
- **Power BI DirectQuery & 120 BI Analysts:** **Databricks SQL Warehouse** (Serverless or Pro) with multi-cluster concurrency scaling, Photon acceleration, and 10-minute auto-stop.
- **ML Failure Prediction Models:** **Dedicated access mode** compute with Databricks Runtime ML reading curated Silver/Gold Delta tables directly (zero warehouse copy), tracked in **MLflow** and registered in **Unity Catalog**.
- **Interactive Development:** Serverless notebooks or policy-capped classic compute with mandatory 30-minute auto-termination.

### Extension: Three-Tier Evidence Deliverables Required Before Proposal B Production Cut-Over

1. **`code present`:** Reviewed Git repository with modular Python packages, Declarative Automation Bundles (`databricks.yml`), Terraform landing-zone modules, and YAML Data Contracts.
1. **`locally validated`:** Automated CI `pytest` suite validating telemetry unit bounds, XML parsing, quarantine routing, deduplication, and fail-closed reconciliation on hostile synthetic fixtures.
1. **`cloud validated`:** Staging workspace execution logs under service-principal identity proving ADLS Gen2 private networking, Unity Catalog VIN masking (including negative access tests), `system.access.table_lineage` continuity, SQL Warehouse concurrency benchmarks, and `system.billing.usage` cost-per-run estimates.
