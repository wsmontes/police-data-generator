"""
vehicles.py — Geradores de: vehicle, lpr_reading, cargo.

Padrões:
- cargo_theft_cell: mesmos veículos + telefones aparecem em múltiplos roubos
- LPR coverage: ~40% dos veículos têm leituras
"""

from __future__ import annotations

import random

import pandas as pd

from generators.base import BaseGenerator
from generators.static import VEICULOS, CORES_VEICULO, CORES_PESOS, TIPOS_MERCADORIA


def _gen_placa() -> str:
    """Gera placa no formato Mercosul (AAA0A00)."""
    letras = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    return (
        random.choice(letras)
        + random.choice(letras)
        + random.choice(letras)
        + str(random.randint(0, 9))
        + random.choice(letras)
        + str(random.randint(0, 9))
        + str(random.randint(0, 9))
    )


class VehicleGenerator(BaseGenerator):
    def generate(self) -> pd.DataFrame:
        n = self.config["volumes"]["vehicles"]
        person_df = self.ctx["person"]
        company_df = self.ctx["company"]

        targets = person_df[person_df["is_target"]]
        target_cpfs = set(targets["cpf"])
        person_cpfs = list(person_df["cpf"])
        company_cnpjs = list(company_df["cnpj"])

        placas_seen = set()
        rows = []
        for i in range(1, n + 1):
            placa = _gen_placa()
            while placa in placas_seen:
                placa = _gen_placa()
            placas_seen.add(placa)

            marca, modelo = random.choice(VEICULOS)
            cor = random.choices(CORES_VEICULO, weights=CORES_PESOS, k=1)[0]
            ano = random.randint(2005, 2025)

            # 85% pessoa física, 15% empresa
            if random.random() < 0.85:
                if random.random() < 0.2 and target_cpfs:
                    proprietario = random.choice(list(target_cpfs))
                else:
                    proprietario = random.choice(person_cpfs)
            else:
                proprietario = random.choice(company_cnpjs) if company_cnpjs else random.choice(person_cpfs)

            situacao = "regular"
            if proprietario in target_cpfs and random.random() < 0.15:
                situacao = random.choice(["roubado", "clonado", "bloqueado"])

            rows.append({
                "vehicle_id": f"VEH-{i:06d}",
                "placa": placa,
                "chassi": f"9BR{random.randint(100000000000000, 999999999999999)}",
                "marca": marca,
                "modelo": modelo,
                "cor": cor,
                "ano": ano,
                "cpf_cnpj_proprietario": proprietario,
                "situacao": situacao,
            })

        df = pd.DataFrame(rows)
        self.save(df, "vehicle")
        return df


class LprReadingGenerator(BaseGenerator):
    def generate(self) -> pd.DataFrame:
        vehicle_df = self.ctx["vehicle"]
        territory_df = self.ctx["territory"]
        ext_cfg = self.config.get("external", {})
        lpr_coverage = ext_cfg.get("lpr_coverage", 0.40)

        # Câmeras em corredores logísticos e pontos chave
        corridors = territory_df[territory_df["tipo"] == "corredor_logístico"]
        cam_locations = []
        cam_idx = 1
        for _, corr in corridors.iterrows():
            for _ in range(random.randint(2, 5)):
                cam_locations.append({
                    "camera_id": f"CAM-{cam_idx:04d}",
                    "latitude": corr["latitude_centro"] + random.uniform(-0.01, 0.01),
                    "longitude": corr["longitude_centro"] + random.uniform(-0.01, 0.01),
                    "rodovia_ou_via": corr["nome"],
                })
                cam_idx += 1

        # Adicionar câmeras em bairros com tráfego
        real_ter = territory_df[territory_df["tipo"] == "bairro"]
        for _, ter in real_ter.sample(min(10, len(real_ter))).iterrows():
            cam_locations.append({
                "camera_id": f"CAM-{cam_idx:04d}",
                "latitude": ter["latitude_centro"] + random.uniform(-0.003, 0.003),
                "longitude": ter["longitude_centro"] + random.uniform(-0.003, 0.003),
                "rodovia_ou_via": ter["nome"],
            })
            cam_idx += 1

        sampled = vehicle_df.sample(frac=lpr_coverage, random_state=self.seed)
        months = self.monthly_dates()

        rows = []
        lpr_idx = 1
        for _, veh in sampled.iterrows():
            n_reads = random.randint(1, len(months))
            for _ in range(n_reads):
                month = random.choice(months)
                cam = random.choice(cam_locations)
                dt = month + pd.Timedelta(
                    days=random.randint(0, 27),
                    hours=random.randint(0, 23),
                    minutes=random.randint(0, 59),
                )
                rows.append({
                    "lpr_id": f"LPR-{lpr_idx:08d}",
                    "placa": veh["placa"],
                    "data_hora": dt.strftime("%Y-%m-%d %H:%M:%S"),
                    "latitude": cam["latitude"],
                    "longitude": cam["longitude"],
                    "camera_id": cam["camera_id"],
                    "rodovia_ou_via": cam["rodovia_ou_via"],
                })
                lpr_idx += 1

        df = pd.DataFrame(rows)
        self.save(df, "lpr_reading")
        return df


class CargoGenerator(BaseGenerator):
    def generate(self) -> pd.DataFrame:
        vehicle_df = self.ctx["vehicle"]
        company_df = self.ctx["company"]
        person_df = self.ctx["person"]

        target_cpfs = set(person_df[person_df["is_target"]]["cpf"])
        shell_cnpjs = set(company_df[company_df["is_shell"]]["cnpj"])
        all_cnpjs = list(company_df["cnpj"])

        # Veículos de carga (modelos maiores)
        cargo_models = ["Strada", "S10", "Toro", "Saveiro", "Hilux", "Duster"]
        cargo_vehicles = vehicle_df[vehicle_df["modelo"].isin(cargo_models)]
        if cargo_vehicles.empty:
            cargo_vehicles = vehicle_df.sample(min(100, len(vehicle_df)))

        rows = []
        cargo_idx = 1
        for _, veh in cargo_vehicles.iterrows():
            n_cargas = random.randint(1, 4)
            for _ in range(n_cargas):
                remetente = random.choice(all_cnpjs)
                destinatario = random.choice(all_cnpjs)
                while destinatario == remetente:
                    destinatario = random.choice(all_cnpjs)

                tipo = random.choice(TIPOS_MERCADORIA)
                peso = round(random.uniform(100, 25_000), 1)
                valor = round(random.uniform(5_000, 500_000), 2)

                # Cargas roubadas ligadas a alvos
                prop = veh["cpf_cnpj_proprietario"]
                if prop in target_cpfs or destinatario in shell_cnpjs:
                    status = random.choices(
                        ["em_transito", "entregue", "roubada", "apreendida"],
                        weights=[10, 30, 40, 20], k=1
                    )[0]
                else:
                    status = random.choices(
                        ["em_transito", "entregue", "roubada", "apreendida"],
                        weights=[15, 75, 7, 3], k=1
                    )[0]

                rows.append({
                    "cargo_id": f"CARGO-{cargo_idx:07d}",
                    "tipo_mercadoria": tipo,
                    "peso_kg": peso,
                    "valor_estimado": valor,
                    "nota_fiscal": f"NF-{random.randint(100000, 999999)}",
                    "cnpj_remetente": remetente,
                    "cnpj_destinatario": destinatario,
                    "vehicle_id": veh["vehicle_id"],
                    "status": status,
                })
                cargo_idx += 1

        df = pd.DataFrame(rows)
        self.save(df, "cargo")
        return df
