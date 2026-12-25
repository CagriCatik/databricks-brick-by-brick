# Advanced Exercises — Chapter 01: Data Engineering Foundations

______________________________________________________________________

## Exercise 3.1 (Failure-Oriented): Batch versus Streaming Watermark and Reconciliation Trade-Off

### Problem Statement

A manufacturing plant runs the IoT PLC pipeline modelled in [../examples/04-batch-vs-streaming-simulator.py](../examples/04-batch-vs-streaming-simulator.py). Operations supervisors require **near-real-time fault alerts in under 45 seconds average latency**, whilst Plant Finance requires **100% fault-count accuracy** per shift for OEE regulatory reporting.

During a shop-floor Wi-Fi outage, PLC `CNC-02` buffers events for 90–100 seconds and PLC `CNC-04` suffers a 230-second outage (`EVT-09`). With a tight 30-second watermark, the stream misses 3 out of 8 faults; with a 120-second watermark, it still misses 1 out of 8 faults (`EVT-09`).

Extend the simulation in Python to implement a **Unified Lakehouse Dual-SLA Pattern**:

1. Calibrated streaming path (`watermark = 120s`) producing *provisional* live alerts + routing late events falling behind the watermark (`event_time_s < watermark`) into a `late_events_side_output` queue rather than silently discarding them.
1. End-of-shift idempotent Delta-style `MERGE` reconciliation combining the streaming output and the late-event side output (or Bronze replay) to guarantee `100%` fault accuracy (`8/8` faults) with zero duplicate counting.

### Learning Objective

Design a unified Lakehouse streaming + reconciliation architecture that satisfies conflicting low-latency and 100%-completeness SLOs without maintaining a legacy dual-codebase Lambda stack.

### Input Dataset / Starting Configuration

The deterministic 10-event shift dataset from `generate_iot_shift_events()` in [../examples/04-batch-vs-streaming-simulator.py](../examples/04-batch-vs-streaming-simulator.py), plus an injected duplicate replay of `EVT-09` to test idempotency.

### Constraints

- Python 3.12 stdlib only (`LOCAL_PYTHON`).
- Average visibility latency of provisional live alerts must remain `< 40s`.
- Final reconciled shift fault count must equal `8` (ground truth) even when `EVT-09` is replayed twice.

### Expected Result

- Working Python simulation showing:
  - Provisional live stream: `9/10` events captured, `7/8` faults, latency `33.3s`, `1` event (`EVT-09`) routed to late side-output.
  - Idempotent reconciled Gold table: `10/10` unique `event_id`s, `8/8` faults, `0` duplicates after double replay.
- Clear SLA contract wording distinguishing the *provisional* live Data Product from the *authoritative reconciled* shift Data Product.

### Acceptance Criteria

- No silent late-event drops: `len(stream_captured) + len(late_side_output) == len(unique_source_events)`.
- Reconciled Gold table passes idempotency assertion under duplicate replay.
- Explains why raising the watermark arbitrarily to 10 minutes is an anti-pattern for stateful streaming (state memory growth and delayed window closure).

### Optional Extension Tasks

- Compute the `p95` and `p99` transport lag (`ingest_time_s - event_time_s`) from the input stream and explain how observability on lag percentiles informs watermark calibration in production.

______________________________________________________________________

## Exercise 3.2: Multi-Domain Data Mesh Topology and Unity Catalog Governance Design

### Problem Statement

An enterprise mobility company has three autonomous engineering domains:

- **Vehicle Telemetry** (5 TB/month CAN-bus signals, streaming + batch, pseudonymous `vin` identifier).
- **Vehicle Test Automation** (500 GB/month HIL XML test reports and CI release pass/fail metrics).
- **Financial Fleet Billing** (200 GB/month multi-currency customer invoices containing direct PII: customer name, email, billing address).

Each domain currently wants to deploy its own isolated Azure Databricks workspace, copy each other's raw storage containers via SFTP/ADF, and manage permissions using personal lead-engineer accounts.

Design a **Federated Data Mesh Architecture** on Azure Databricks that preserves domain autonomy whilst preventing silos, duplicated ingestion, and governance drift.

### Learning Objective

Translate Data Mesh's four principles into concrete Azure Databricks and Unity Catalog boundaries (accounts, workspaces, catalogues, ownership groups, Data Products, contracts, and federated governance).

### Input Dataset / Starting Configuration

The three domain profiles and anti-pattern proposals described above.

### Constraints

- Reject workspace-per-domain sprawl unless a strict regulatory/network boundary demands it.
- Reject personal user ownership (`OWNER TO user@company.com`) in Unity Catalog.
- Ensure cross-domain consumers read only curated Gold Data Products, never another domain's Bronze or raw Landing Volumes.

### Expected Result

1. A Mermaid architecture diagram showing `Account -> Regional UC Metastore -> Shared dev/test/prod Workspaces -> Domain Catalogs (telemetry_prod, testauto_prod, billing_prod)`.
1. A governance matrix defining for each domain: Catalog Name, Owner Entra ID Group, Internal Schemas (`bronze`/`silver`/`quarantine`), Published Gold Data Product, PII/Masking Controls, and Cross-Domain Consumers.
1. A platform-vs-domain responsibility split (RACI) clarifying what the central Self-Serve Platform Team owns versus what each Domain Team owns.

### Acceptance Criteria

- Addresses all four Data Mesh principles explicitly.
- Eliminates duplicate source ingestion (for example, Vehicle Telemetry publishes a conformed `gold.fleet_trip_mileage` Data Product consumed by Financial Fleet Billing via Unity Catalog `SELECT` grant).
- Enforces automated federated governance (PII column masks, compute policies, cost attribution tags, CI contract validation).

### Optional Extension Tasks

- Explain under what specific legal or cloud-networking conditions Financial Fleet Billing *would* legitimately require a separate isolated Azure Databricks workspace whilst still sharing the same regional Unity Catalog metastore.

______________________________________________________________________

## Exercise 3.3: Single-Server versus Azure Databricks Architecture Review

### Problem Statement

Two internal engineering teams submit architecture proposals requesting dedicated Azure Databricks workspaces with always-on all-purpose clusters:

- **Proposal A (Regional Test-Bench Analytics):** 4 mechanical engineers analyse 12 GB/year of exported CSV test-bench measurements once per week in Python/SQL. No streaming, no PII, no external BI users, no ML serving, 15-minute acceptable runtime.
- **Proposal B (Connected-Fleet Reliability Platform):** 45 engineers and 120 BI analysts across 4 domains process 18 TB/year of streaming vehicle telemetry + nightly HIL XML reports + ERP warranty claims, requiring GDPR VIN masking, column-level lineage for safety audits, Power BI DirectQuery dashboards, and ML failure-prediction models.

Write a senior-engineer architecture review evaluating both proposals using the **single-server vs Databricks decision framework** and **compute selection matrix**.

### Learning Objective

Make economically and operationally defensible platform build-versus-simplify decisions instead of defaulting to distributed infrastructure everywhere.

### Input Dataset / Starting Configuration

Proposals A and B above.

### Constraints

- Do not justify Databricks with vague claims such as "it is scalable" or "industry standard".
- For any approved Databricks workload, reject always-on all-purpose clusters for scheduled jobs and specify the exact right-sized compute product per workload.

### Expected Result

1. Clear **Approve / Reject / Modify** recommendation for Proposal A and Proposal B backed by a multi-criteria comparison matrix (volume, latency/cold start, concurrency, workload diversity, governance/compliance, TCO/operational overhead).
1. For Proposal A: concrete single-server alternative stack (for example, DuckDB + Parquet + versioned Python/SQL scripts in Git).
1. For Proposal B: exact Azure Databricks component and compute mapping (Unity Catalog, Delta Lake, Auto Loader / Structured Streaming, Lakeflow Jobs on ephemeral job/serverless compute, Databricks SQL Warehouse for Power BI, Dedicated ML compute for training).

### Acceptance Criteria

- Rejects Databricks for Proposal A with concrete overhead arguments (cluster cold-start latency, Azure VNet/IaC/UC maintenance cost outweighing 12 GB/year single-team benefit).
- Approves and modifies Proposal B by replacing always-on all-purpose clusters with separated workload-appropriate compute (Lakeflow Job compute + SQL Warehouse + Dedicated ML compute).
- Defines clear growth triggers under which Proposal A would legitimately graduate to the shared corporate Databricks workspace in the future.

### Optional Extension Tasks

- List the exact **three-tier evidence** deliverables you would require from Proposal B's team before approving production cut-over (`code present` -> `locally validated` -> `cloud validated`).
