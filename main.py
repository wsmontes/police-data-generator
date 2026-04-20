#!/usr/bin/env python3
"""
main.py — Orquestrador do gerador de dados sintéticos policiais.

Executa todos os geradores na ordem de dependência:
  reference → people → organizations → companies → telecom →
  financial → vehicles → locations → events → evidence → fraud_injection
"""

from __future__ import annotations

import time
from pathlib import Path

from generators.base import load_config, BaseGenerator

# --- Reference ---
from generators.reference import TerritoryGenerator, PoliceUnitGenerator, CellTowerGenerator
# --- People ---
from generators.people import PersonGenerator, PersonAliasGenerator
# --- Organizations ---
from generators.organizations import (
    OrganizationGenerator,
    OrganizationMemberGenerator,
    TerritoryControlGenerator,
)
# --- Companies ---
from generators.companies import CompanyGenerator
# --- Telecom ---
from generators.telecom import (
    PhoneLineGenerator,
    DeviceGenerator,
    CallRecordGenerator,
)
# --- Financial ---
from generators.financial import (
    BankAccountGenerator,
    PixKeyGenerator,
    FinancialTransactionGenerator,
    SuspiciousReportGenerator,
)
# --- Vehicles ---
from generators.vehicles import VehicleGenerator, LprReadingGenerator, CargoGenerator
# --- Locations ---
from generators.locations import LocationGenerator
# --- Events ---
from generators.events import (
    OperationGenerator,
    PoliceReportGenerator,
    PoliceReportPartyGenerator,
    InvestigationGenerator,
    ArrestGenerator,
    SeizureGenerator,
    WarrantGenerator,
    WiretapGenerator,
)
# --- Evidence ---
from generators.evidence import (
    EvidenceGenerator,
    ChainOfCustodyGenerator,
    SourceAssessmentGenerator,
    IntelReportGenerator,
)
# --- Fraud injection (pós-processamento) ---
from generators.fraud_injection import FraudInjector


# ---------------------------------------------------------------------------
# Pipeline
# ---------------------------------------------------------------------------

PIPELINE: list[tuple[str, type[BaseGenerator]]] = [
    # Layer 0 — Reference
    ("territory",           TerritoryGenerator),
    ("police_unit",         PoliceUnitGenerator),
    ("cell_tower",          CellTowerGenerator),
    # Layer 1 — Core entities
    ("person",              PersonGenerator),
    ("person_alias",        PersonAliasGenerator),
    ("organization",        OrganizationGenerator),
    ("organization_member", OrganizationMemberGenerator),
    ("territory_control",   TerritoryControlGenerator),
    ("company",             CompanyGenerator),
    # Layer 2 — Telecom
    ("phone_line",          PhoneLineGenerator),
    ("device",              DeviceGenerator),
    ("call_record",         CallRecordGenerator),
    # Layer 3 — Financial
    ("bank_account",        BankAccountGenerator),
    ("pix_key",             PixKeyGenerator),
    ("financial_transaction", FinancialTransactionGenerator),
    ("suspicious_report",   SuspiciousReportGenerator),
    # Layer 4 — Mobility
    ("vehicle",             VehicleGenerator),
    ("lpr_reading",         LprReadingGenerator),
    ("cargo",               CargoGenerator),
    # Layer 5 — Locations
    ("location",            LocationGenerator),
    # Layer 6 — Events
    ("operation",           OperationGenerator),
    ("police_report",       PoliceReportGenerator),
    ("police_report_party", PoliceReportPartyGenerator),
    ("investigation",       InvestigationGenerator),
    ("arrest",              ArrestGenerator),
    ("seizure",             SeizureGenerator),
    ("warrant",             WarrantGenerator),
    ("wiretap",             WiretapGenerator),
    # Layer 7 — Evidence & governance
    ("evidence",            EvidenceGenerator),
    ("chain_of_custody",    ChainOfCustodyGenerator),
    ("source_assessment",   SourceAssessmentGenerator),
    ("intel_report",        IntelReportGenerator),
    # Layer 8 — Fraud injection (post-processing)
    ("_fraud_injection",    FraudInjector),
]


def run(config_path: str = "config.yaml") -> None:
    config = load_config(config_path)
    ctx: dict = {}

    output_dir = Path(config.get("output_dir", "./output"))
    output_dir.mkdir(parents=True, exist_ok=True)

    print(f"{'='*60}")
    print(f" Police Data Generator")
    print(f" Seed: {config.get('seed', 42)}")
    print(f" Period: {config['date_range']['start']} → {config['date_range']['end']}")
    print(f" Output: {output_dir.resolve()}")
    print(f"{'='*60}\n")

    t0 = time.perf_counter()

    for table_name, gen_cls in PIPELINE:
        t1 = time.perf_counter()
        gen = gen_cls(config, ctx)
        df = gen.generate()

        # Store result in shared context (skip internal tables)
        if not table_name.startswith("_"):
            ctx[table_name] = df

        elapsed = time.perf_counter() - t1
        rows = len(df) if df is not None else 0
        print(f"  [{elapsed:6.2f}s]  {table_name:<28s}  {rows:>8,} rows")

    total = time.perf_counter() - t0
    print(f"\n{'='*60}")
    print(f" Done in {total:.1f}s")
    print(f" Tables generated: {len(PIPELINE)}")

    # Summary of output files
    csv_files = sorted(output_dir.glob("*.csv"))
    total_rows = 0
    print(f" Output files ({len(csv_files)}):\n")
    for f in csv_files:
        import pandas as pd
        n = sum(1 for _ in open(f)) - 1  # rows minus header
        total_rows += n
        print(f"    {f.name:<35s} {n:>10,} rows")

    print(f"\n  Total rows: {total_rows:,}")
    print(f"{'='*60}")


if __name__ == "__main__":
    run()
