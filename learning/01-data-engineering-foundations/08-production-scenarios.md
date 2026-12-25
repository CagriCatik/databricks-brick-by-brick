# 08 — Multi-Domain Production Scenarios

Foundational principles become concrete when applied across contrasting operational constraints. The five production scenarios below demonstrate how the Data Engineering Lifecycle, Medallion contracts, Data Contracts, Lineage, and the Evidence Taxonomy adapt across distinct industries.

## Scenario 1: Formula 1 Race Analytics Lakehouse (Batch + Incremental Reference Project)

### Business Context and Problem

A motorsport analytics team maintains decades of Formula 1 race archives (circuits, constructors, drivers, qualifying results, pit stops, and lap times) alongside weekly race-weekend updates. Analysts and broadcasters need consistent answers to multi-era questions (such as identifying the most dominant drivers and teams across scoring-system eras) via **AI/BI Dashboards** and **Genie** natural-language queries, without manual CSV spreadsheets.

### Architectural Design

```mermaid
flowchart LR
    RAW["Landing Volume (FIA CSV / JSON Drops)"] --> BRZ["Bronze Delta Tables (Raw + _metadata.file_path + batch_id)"]
    BRZ --> SLV["Silver Delta Tables (Typed, UTC, Deduplicated, Canonical Keys)"]
    BRZ --> QRT["Quarantine Tables (Corrupt Rows + Violation Codes)"]
    SLV --> GLD["Gold Dimensional Model (Driver/Constructor Standings, Dominant Eras)"]
    GLD --> DASH["AI/BI Dashboards and Genie"]
```

- **Paradigm:** **ELT** with **batch / incremental** loading per race weekend (`AvailableNow` / Lakeflow Jobs). Continuous 24/7 streaming is unnecessary for post-race classification files and would waste compute.
- **Layer Grains:**
  - `bronze.lap_times`: one raw line per `(ingestion_batch_id, source_file, line_number)`.
  - `silver.lap_times`: unique `(race_id, driver_id, lap)` with validated millisecond duration (`lap_ms > 0`).
  - `gold.constructor_season_standings`: one row per `(season_year, constructor_id)` with deterministic normalised era points.
- **Replayability Value:** When analysts revise the historical points-normalisation formula to compare 1980s and 2020s constructors fairly, Gold is rebuilt directly from immutable Silver/Bronze Delta tables with full Unity Catalog lineage back to source files.

## Scenario 2: Automotive CAN-Bus Vehicle Telemetry and HIL Test Automation

### Business Context and Problem

An automotive engineering organisation collects high-volume CAN-bus telemetry from test-fleet vehicles (battery thermal signals, inverter voltage, regenerative braking) alongside XML/JUnit execution reports from Hardware-in-the-Loop (HIL) regression benches. Engineers previously parsed raw files on local workstations, causing hours of repeated parsing, conflicting unit conversions, and lost test provenance.

### Architectural Design

- **Storage Unification:** Raw binary/JSON CAN exports and XML test reports land in **Unity Catalog Volumes** (unstructured/semi-structured governance), whilst parsed signals and test facts persist in **Delta Lake** tables.
- **Data Contract Enforcement:** Telemetry ingestion enforces strict physical signal contracts (`-40.0 <= pack_temp_c <= 120.0`, UTC timestamps, valid firmware semantic versions). Firmware updates that accidentally change signal scaling fail the contract gate and route affected frames to `quarantine.can_signals` rather than poisoning fleet thermal KPIs.
- **Test Automation Medallion Mapping:**
  - **Bronze:** Raw XML test report payloads + CI build SHA + HIL bench ID.
  - **Silver:** Normalised `test_runs`, `test_cases`, `test_steps`, and categorised `error_signatures`.
  - **Gold:** Release readiness KPIs (pass rate by ECU firmware version, flaky-test index, mean time to triage).
- **Compute Selection:** Ephemeral **Lakeflow Job** compute parses nightly HIL runs; **Databricks SQL Warehouses** serve concurrent test-engineering dashboards; **Dedicated ML compute** trains anomaly detectors directly on Silver feature tables without exporting data to a separate warehouse.

## Scenario 3: Manufacturing Shop-Floor IoT Predictive Maintenance

### Business Context and Problem

A manufacturing plant operates 450 PLC-instrumented CNC machines emitting vibration, spindle temperature, and machine-state heartbeats every 5 seconds. Operations supervisors want near-real-time downtime alerts within 60 seconds, whilst plant finance requires reconciled shift-level Overall Equipment Effectiveness (OEE) reports every morning.

### Architectural Design

- **Unified Batch + Streaming Lakehouse (No Lambda Duplication):**
  - PLC events stream via Azure Event Hubs into `bronze.plc_events` using Spark Structured Streaming (micro-batch trigger every 15 seconds).
  - `silver.machine_state_events` applies a **2-minute event-time watermark** (calibrated to observed shop-floor Wi-Fi reconnect buffering) to produce near-real-time operational alerts for `gold.live_line_status`.
  - To handle rare extended PLC outages (> 2 minutes offline where events arrive late), a scheduled shift-end reconciliation job runs an idempotent Delta `MERGE` from `bronze.plc_events` into `gold.shift_oee_reconciled`.
- **Explicit Data Product SLAs:** Operations consumes `gold.live_line_status` (SLA: `< 60s` freshness, documented as *provisional*); Plant Finance consumes `gold.shift_oee_reconciled` (SLA: closed shift + 30 minutes, documented as *authoritative reconciled*). Both trace lineage to the exact same `bronze.plc_events` Delta table.

## Scenario 4: Financial Payment Reconciliation and Prototype-to-Cloud Promotion

### Business Context and Problem

A payments engineering team builds a synthetic payment reconciliation pipeline processing multi-currency transaction batches (`EUR`, `USD`, `CHF`, plus invalid/unsupported currency codes such as `XXX`) to verify settlement totals and isolate malformed transactions.

During an architecture review, a stakeholder asks: *"Is this local prototype already a production Azure Databricks pipeline?"*

### Worked Architecture and Evidence Analysis

**1. Exact Layer Grains and Controls:**

- **Raw / Bronze grain:** One record per `(batch_id, row_id)` preserving exact source identity and payload; `tx_id` is the business key.
- **Silver accepted / Quarantine:** Validated transactions with exact integer minor-unit amounts (`signed_cents`, avoiding floating-point rounding drift), valid ISO-4217 currencies, and deduplicated `tx_id`. Malformed or rejected-currency rows (`XXX`) route to Quarantine with explicit violation codes.
- **Gold monthly grain:** One row per `(month, currency)` preserving signed integer cents per currency (never summing mixed currencies).
- **Reconciliation and Fail-Closed Publication Gate:** An independent reconciliation control verifies:
  1. Row conservation: `raw_count == accepted_count + quarantined_count`.
  1. Business-key uniqueness on accepted `tx_id`.
  1. Exact signed-cent totals per currency matching raw valid inputs.
  1. Source identity completeness.

In a baseline prototype where Gold is written *before* reconciliation executes, a control failure still leaves unverified Gold figures visible to consumers. In production, the pipeline must enforce a **fail-closed publication gate**: stage Gold candidates, run reconciliation, and promote/publish Gold **only** when every currency control passes.

**2. Applying the Three-Tier Evidence Taxonomy Honestly:**

```text
Local Prototype Path (Tier 2 — Locally Validated):
  source JSONL -> local Python / SQLite -> reconciliation -> HTML summary

Proposed Azure Databricks Path (Tier 1 — Code Present until executed in cloud):
  source JSONL (ADLS Gen2 Volume) -> Lakeflow Job + Delta Lake + Unity Catalog -> governed consumers
```

Suppose a local deterministic run on synthetic parameters (20 customers, 100 rows per batch across 2 batches plus hostile edge cases) produces **212 raw rows, 200 accepted Silver rows, and 12 quarantined rows**, with all four currency controls (`CHF`, `EUR`, `USD`, and rejected `XXX`) reporting `PASS`.

- **What this proves (`locally validated`):** Transformation grain, integer-cent arithmetic, deduplication, quarantine routing, and reconciliation logic behave deterministically on synthetic input.
- **What this does NOT prove (`cloud validated`):** Does **not** prove Azure Databricks cluster execution, Unity Catalog permissions, ADLS Gen2 private networking, Delta OCC concurrency under production scale, or regulatory approval. Those claims require Tier 3 execution in an authorised cloud workspace.

## Scenario 5: Multi-Domain E-Commerce Data Mesh on Unity Catalog

### Business Context and Problem

A growing retail organisation with four autonomous product domains — *Checkout & Orders*, *Inventory & Warehouse*, *Customer Logistics*, and *Pricing* — suffers from a 6-week backlog in a central BI team. Each domain wants autonomy, yet executive leadership requires consistent company-wide net revenue and GDPR compliance.

### Architectural Design

- **Domain Ownership via Unity Catalog Catalogs:** Rather than spinning up four disconnected workspaces, the platform team provides shared `dev`, `test`, and `prod` workspaces backed by one regional **Unity Catalog Metastore** with domain-owned catalogues (`orders_prod`, `inventory_prod`, `logistics_prod`, `pricing_prod`).
- **Self-Serve Platform:** Central platform engineers maintain Terraform modules, compute policies, and reusable **Declarative Automation Bundles** templates so domain teams deploy governed pipelines in hours instead of weeks.
- **Data Products & Contracts:** Each domain exposes only its `gold` schema (`orders_prod.gold.net_order_lines`) to other domains via `SELECT` grants; `bronze` and `silver` remain internal to the owning domain group. Breaking changes follow SemVer `MAJOR` dual-run deprecation notices, validated automatically against `system.access.table_lineage` before merging PRs.
- **Federated Computational Governance:** PII tags (`pii_email`, `pii_address`), dynamic column masks, and GDPR retention policies are defined once centrally and enforced automatically across every domain catalogue via Unity Catalog.

In [09-knowledge-check.md](09-knowledge-check.md), test your mastery of all foundational concepts, architectural trade-offs, and `ARCH-*` platform design questions.
