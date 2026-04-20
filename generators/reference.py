"""
reference.py — Tabelas de referência: territory, police_unit, cell_tower.
"""

from __future__ import annotations

import random

import pandas as pd

from generators.base import BaseGenerator
from generators.static import (
    TERRITORIES,
    POLICE_UNITS,
    OPERADORAS,
    OPERADORAS_PESOS,
)


class TerritoryGenerator(BaseGenerator):
    def generate(self) -> pd.DataFrame:
        rows = []
        for idx, (nome, tipo, municipio, zona, lat, lon, pop, renda) in enumerate(TERRITORIES, start=1):
            rows.append({
                "territory_id": f"TER-{idx:04d}",
                "nome": nome,
                "tipo": tipo,
                "municipio": municipio,
                "zona": zona,
                "latitude_centro": lat,
                "longitude_centro": lon,
                "populacao_estimada": pop,
                "renda_media": renda,
            })
        df = pd.DataFrame(rows)
        self.save(df, "territory")
        return df


class PoliceUnitGenerator(BaseGenerator):
    def generate(self) -> pd.DataFrame:
        territory_df = self.ctx["territory"]
        name_to_tid = dict(zip(territory_df["nome"], territory_df["territory_id"]))

        rows = []
        for unit_id, nome, tipo, bairro_ref in POLICE_UNITS:
            tid = name_to_tid.get(bairro_ref, territory_df.iloc[0]["territory_id"])
            rows.append({
                "unit_id": unit_id,
                "nome": nome,
                "tipo": tipo,
                "territory_id": tid,
                "endereco": f"Rua {bairro_ref}, s/n",
            })
        df = pd.DataFrame(rows)
        self.save(df, "police_unit")
        return df


class CellTowerGenerator(BaseGenerator):
    def generate(self) -> pd.DataFrame:
        n = self.config["volumes"]["cell_towers"]
        territory_df = self.ctx["territory"]

        # Filtra territórios que são bairros ou comunidades (têm população)
        real_territories = territory_df[territory_df["populacao_estimada"] > 0]
        ter_ids = list(real_territories["territory_id"])
        ter_lats = dict(zip(real_territories["territory_id"], real_territories["latitude_centro"]))
        ter_lons = dict(zip(real_territories["territory_id"], real_territories["longitude_centro"]))

        rows = []
        for i in range(1, n + 1):
            tid = random.choice(ter_ids)
            base_lat = ter_lats[tid]
            base_lon = ter_lons[tid]
            # Jitter de ~500m ao redor do centro do bairro
            lat = base_lat + random.uniform(-0.005, 0.005)
            lon = base_lon + random.uniform(-0.005, 0.005)
            operadora = random.choices(OPERADORAS, weights=OPERADORAS_PESOS, k=1)[0]

            rows.append({
                "erb_id": f"ERB-{i:05d}",
                "latitude": round(lat, 6),
                "longitude": round(lon, 6),
                "bairro_id": tid,
                "operadora": operadora,
                "raio_cobertura_m": random.choice([300, 500, 800, 1000, 1500]),
            })
        df = pd.DataFrame(rows)
        self.save(df, "cell_tower")
        return df
