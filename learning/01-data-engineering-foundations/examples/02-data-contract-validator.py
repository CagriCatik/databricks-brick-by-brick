#!/usr/bin/env python3
"""Example 02: Data Contract Validator with Quarantine and Fail-Closed Gate.

Environment Tag: LOCAL_PYTHON (Python 3.12 stdlib only, deterministic synthetic data).

Validates synthetic automotive battery telemetry and financial settlement records
against explicit machine-readable Data Contracts, catching both structural drift
and silent semantic drift (unit changes, invalid enums, duplicate primary keys),
and enforces a fail-closed Gold publication gate.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime
from typing import Any


@dataclass(frozen=True)
class ContractResult:
    contract_id: str
    contract_version: str
    raw_count: int
    accepted: list[dict[str, Any]]
    quarantined: list[dict[str, Any]]
    quarantine_ratio: float
    publication_gate_passed: bool
    gate_reason: str


def is_valid_iso_utc(value: Any) -> bool:
    if not isinstance(value, str) or not value.endswith("Z"):
        return False
    try:
        datetime.fromisoformat(value.replace("Z", "+00:00"))
        return True
    except ValueError:
        return False


def validate_against_contract(
    records: list[dict[str, Any]],
    contract: dict[str, Any],
) -> ContractResult:
    """Validate records against a declarative contract and enforce a fail-closed gate."""
    accepted: list[dict[str, Any]] = []
    quarantined: list[dict[str, Any]] = []
    seen_keys: set[tuple[Any, ...]] = set()

    key_columns: list[str] = contract["primary_key"]
    column_rules: dict[str, dict[str, Any]] = contract["columns"]

    for row in records:
        violations: list[str] = []

        for col_name, rules in column_rules.items():
            val = row.get(col_name)
            if val is None:
                if not rules.get("nullable", True):
                    violations.append(f"NULL_NOT_ALLOWED:{col_name}")
                continue

            expected_type = rules["type"]
            if expected_type == "str":
                if not isinstance(val, str):
                    violations.append(f"INVALID_TYPE:{col_name}")
                    continue
                if "prefix" in rules and not val.startswith(rules["prefix"]):
                    violations.append(f"INVALID_PREFIX:{col_name}")
                if "allowed" in rules and val not in rules["allowed"]:
                    violations.append(f"INVALID_ENUM:{col_name}={val}")
            elif expected_type == "int":
                if not isinstance(val, int) or isinstance(val, bool):
                    violations.append(f"INVALID_TYPE:{col_name}")
                    continue
            elif expected_type == "float":
                if not isinstance(val, (int, float)) or isinstance(val, bool):
                    violations.append(f"INVALID_TYPE:{col_name}")
                    continue
                if "min" in rules and val < rules["min"]:
                    violations.append(f"BELOW_MIN:{col_name}={val}")
                if "max" in rules and val > rules["max"]:
                    violations.append(f"ABOVE_MAX:{col_name}={val}")
            elif expected_type == "iso_utc":
                if not is_valid_iso_utc(val):
                    violations.append(f"INVALID_ISO_UTC:{col_name}")

        # Primary key uniqueness check (only if all key fields are present)
        if not any(v.startswith("NULL_NOT_ALLOWED:") for v in violations):
            pk_tuple = tuple(row.get(k) for k in key_columns)
            if pk_tuple in seen_keys:
                violations.append(f"DUPLICATE_PRIMARY_KEY:{pk_tuple}")
            else:
                seen_keys.add(pk_tuple)

        if violations:
            quarantined.append({"record": row, "violations": violations})
        else:
            accepted.append(row)

    # Conservation invariant: zero silent drops
    assert len(accepted) + len(quarantined) == len(records)

    raw_count = len(records)
    quarantine_ratio = (len(quarantined) / raw_count) if raw_count > 0 else 0.0
    max_ratio = float(contract["max_quarantine_ratio"])

    if raw_count == 0:
        gate_passed = False
        gate_reason = "EMPTY_BATCH"
    elif quarantine_ratio > max_ratio:
        gate_passed = False
        gate_reason = (
            f"QUARANTINE_RATIO_EXCEEDED ({quarantine_ratio:.1%} > {max_ratio:.1%})"
        )
    else:
        gate_passed = True
        gate_reason = f"PASS ({quarantine_ratio:.1%} <= {max_ratio:.1%})"

    return ContractResult(
        contract_id=contract["contract_id"],
        contract_version=contract["version"],
        raw_count=raw_count,
        accepted=accepted,
        quarantined=quarantined,
        quarantine_ratio=quarantine_ratio,
        publication_gate_passed=gate_passed,
        gate_reason=gate_reason,
    )


def main() -> None:
    print("=== Chapter 01 Example 02: Data Contract Validator & Fail-Closed Gate ===")

    # Contract 1: Automotive Battery Telemetry
    telemetry_contract: dict[str, Any] = {
        "contract_id": "automotive_battery_telemetry",
        "version": "1.1.0",
        "owner_group": "powertrain-data-engineering",
        "primary_key": ["vehicle_id", "recorded_at_utc"],
        "max_quarantine_ratio": 0.25,
        "columns": {
            "vehicle_id": {"type": "str", "nullable": False, "prefix": "VEH-"},
            "recorded_at_utc": {"type": "iso_utc", "nullable": False},
            "pack_temp_c": {"type": "float", "nullable": False, "min": -40.0, "max": 120.0},
            "pack_voltage_v": {"type": "float", "nullable": False, "min": 200.0, "max": 900.0},
            "status_code": {"type": "str", "nullable": False, "allowed": ["OK", "WARN", "FAULT"]},
        },
    }

    # Batch A: Mostly clean with 1 invalid enum (within 25% threshold -> PASS)
    batch_a = [
        {"vehicle_id": "VEH-1001", "recorded_at_utc": "2026-06-15T10:00:00Z", "pack_temp_c": 31.5, "pack_voltage_v": 402.1, "status_code": "OK"},
        {"vehicle_id": "VEH-1002", "recorded_at_utc": "2026-06-15T10:00:00Z", "pack_temp_c": 36.2, "pack_voltage_v": 398.4, "status_code": "WARN"},
        {"vehicle_id": "VEH-1003", "recorded_at_utc": "2026-06-15T10:00:00Z", "pack_temp_c": 29.0, "pack_voltage_v": 405.0, "status_code": "OK"},
        {"vehicle_id": "VEH-1004", "recorded_at_utc": "2026-06-15T10:00:00Z", "pack_temp_c": 41.0, "pack_voltage_v": 395.5, "status_code": "OK"},
        {"vehicle_id": "VEH-1005", "recorded_at_utc": "2026-06-15T10:00:00Z", "pack_temp_c": 33.4, "pack_voltage_v": 401.2, "status_code": "UNKNOWN_FW"},
    ]

    res_a = validate_against_contract(batch_a, telemetry_contract)
    assert res_a.publication_gate_passed is True
    assert len(res_a.accepted) == 4 and len(res_a.quarantined) == 1
    print(f"\n[Batch A — Minor Defect] {res_a.contract_id} v{res_a.contract_version}")
    print(f"  Raw={res_a.raw_count} | Accepted={len(res_a.accepted)} | Quarantined={len(res_a.quarantined)}")
    print(f"  Gold Publication Gate: {'OPEN' if res_a.publication_gate_passed else 'BLOCKED'} — {res_a.gate_reason}")
    for q in res_a.quarantined:
        print(f"  Quarantined sample: vehicle={q['record'].get('vehicle_id')}, violations={q['violations']}")

    # Batch B: Firmware regression emits millivolts (402100.0) instead of volts (silent semantic drift!)
    # plus a duplicate key and string-typed temperature -> exceeds 25% threshold -> FAIL-CLOSED!
    batch_b = [
        {"vehicle_id": "VEH-2001", "recorded_at_utc": "2026-06-16T10:00:00Z", "pack_temp_c": 32.0, "pack_voltage_v": 402100.0, "status_code": "OK"},
        {"vehicle_id": "VEH-2002", "recorded_at_utc": "2026-06-16T10:00:00Z", "pack_temp_c": "35.1 C", "pack_voltage_v": 401.0, "status_code": "OK"},
        {"vehicle_id": "VEH-2003", "recorded_at_utc": "2026-06-16T10:00:00Z", "pack_temp_c": 30.2, "pack_voltage_v": 403.5, "status_code": "OK"},
        {"vehicle_id": "VEH-2003", "recorded_at_utc": "2026-06-16T10:00:00Z", "pack_temp_c": 30.2, "pack_voltage_v": 403.5, "status_code": "OK"},
    ]

    res_b = validate_against_contract(batch_b, telemetry_contract)
    assert res_b.publication_gate_passed is False
    assert len(res_b.accepted) == 1 and len(res_b.quarantined) == 3
    print(f"\n[Batch B — Firmware Unit & Schema Drift] {res_b.contract_id} v{res_b.contract_version}")
    print(f"  Raw={res_b.raw_count} | Accepted={len(res_b.accepted)} | Quarantined={len(res_b.quarantined)}")
    print(f"  Gold Publication Gate: {'OPEN' if res_b.publication_gate_passed else 'BLOCKED'} — {res_b.gate_reason}")
    for q in res_b.quarantined:
        print(f"  Quarantined sample: vehicle={q['record'].get('vehicle_id')}, violations={q['violations']}")

    # Contract 2: Financial Payment Reconciliation (Integer Minor-Unit Cents)
    payment_contract: dict[str, Any] = {
        "contract_id": "payment_settlement_events",
        "version": "2.0.0",
        "owner_group": "payments-data-engineering",
        "primary_key": ["tx_id"],
        "max_quarantine_ratio": 0.25,
        "columns": {
            "tx_id": {"type": "str", "nullable": False, "prefix": "TX-"},
            "month": {"type": "str", "nullable": False},
            "currency": {"type": "str", "nullable": False, "allowed": ["EUR", "USD", "CHF"]},
            "signed_cents": {"type": "int", "nullable": False},
        },
    }
    payment_batch = [
        {"tx_id": "TX-001", "month": "2026-06", "currency": "EUR", "signed_cents": 12500},
        {"tx_id": "TX-002", "month": "2026-06", "currency": "EUR", "signed_cents": -2500},
        {"tx_id": "TX-003", "month": "2026-06", "currency": "USD", "signed_cents": 8000},
        {"tx_id": "TX-004", "month": "2026-06", "currency": "CHF", "signed_cents": 4500},
        {"tx_id": "TX-005", "month": "2026-06", "currency": "XXX", "signed_cents": 9999},
    ]
    res_p = validate_against_contract(payment_batch, payment_contract)
    assert res_p.publication_gate_passed is True

    gold_totals: dict[tuple[str, str], int] = defaultdict(int)
    for row in res_p.accepted:
        gold_totals[(row["month"], row["currency"])] += int(row["signed_cents"])

    print(f"\n[Batch C — Financial Reconciliation] {res_p.contract_id} v{res_p.contract_version}")
    print(f"  Raw={res_p.raw_count} | Accepted={len(res_p.accepted)} | Quarantined={len(res_p.quarantined)}")
    print(f"  Gold Publication Gate: {'OPEN' if res_p.publication_gate_passed else 'BLOCKED'} — {res_p.gate_reason}")
    for (month, currency), total_cents in sorted(gold_totals.items()):
        print(f"  Gold (month={month}, currency={currency}): signed_cents={total_cents}")


if __name__ == "__main__":
    main()
