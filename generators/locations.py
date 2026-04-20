"""
locations.py — Gerador de: location (pontos de interesse criminais).
"""

from __future__ import annotations

import random

import pandas as pd
from faker import Faker

from generators.base import BaseGenerator

fake_br = Faker("pt_BR")
fake_br.seed_instance(42)

TIPOS_LOCAL = [
    ("deposito",            20),
    ("ponto_transbordo",    15),
    ("imovel_apoio",        25),
    ("fabrica_clandestina", 10),
    ("boca_de_fumo",        30),
]


class LocationGenerator(BaseGenerator):
    def generate(self) -> pd.DataFrame:
        territory_df = self.ctx["territory"]
        org_df = self.ctx["organization"]

        real_ter = territory_df[territory_df["populacao_estimada"] > 0]
        ter_ids = list(real_ter["territory_id"])
        ter_lats = dict(zip(real_ter["territory_id"], real_ter["latitude_centro"]))
        ter_lons = dict(zip(real_ter["territory_id"], real_ter["longitude_centro"]))
        org_ids = list(org_df["org_id"])

        tipos = [t[0] for t in TIPOS_LOCAL]
        pesos = [t[1] for t in TIPOS_LOCAL]

        # ~3 locations per territory on average
        n_locations = len(ter_ids) * 3

        rows = []
        for i in range(1, n_locations + 1):
            tid = random.choice(ter_ids)
            tipo = random.choices(tipos, weights=pesos, k=1)[0]
            lat = ter_lats[tid] + random.uniform(-0.005, 0.005)
            lon = ter_lons[tid] + random.uniform(-0.005, 0.005)

            # ~60% vinculados a uma organização conhecida
            org_id = random.choice(org_ids) if random.random() < 0.60 else ""

            rows.append({
                "location_id": f"LOC-{i:05d}",
                "tipo": tipo,
                "endereco": f"Rua {fake_br.street_name()}, {random.randint(1, 999)}",
                "latitude": round(lat, 6),
                "longitude": round(lon, 6),
                "bairro_id": tid,
                "org_id": org_id,
            })

        df = pd.DataFrame(rows)
        self.save(df, "location")
        return df
