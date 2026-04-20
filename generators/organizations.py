"""
organizations.py — Geradores de: organization, organization_member, territory_control.
"""

from __future__ import annotations

import random

import pandas as pd

from generators.base import BaseGenerator
from generators.static import FACCOES, MILICIAS


PAPEIS_ORG = ["lider", "gerente", "soldado", "olheiro", "contador", "advogado", "laranja"]
PAPEIS_PESOS = [2, 8, 50, 15, 5, 3, 17]

STATUS_MEMBRO = ["ativo", "preso", "foragido", "morto"]
STATUS_PESOS = [60, 20, 12, 8]


class OrganizationGenerator(BaseGenerator):
    def generate(self) -> pd.DataFrame:
        territory_df = self.ctx["territory"]
        areas = territory_df[territory_df["tipo"] == "area_influencia"]

        rows = []
        # Facções reais
        for sigla, nome, tipo in FACCOES:
            area_match = areas[areas["nome"].str.contains(sigla.replace("_RJ", ""), case=False, na=False)]
            tid = area_match.iloc[0]["territory_id"] if len(area_match) > 0 else territory_df.iloc[0]["territory_id"]
            rows.append({
                "org_id": f"ORG-{sigla}",
                "nome": nome,
                "tipo": tipo,
                "data_identificacao": self.random_date(
                    start=pd.Timestamp("2010-01-01"),
                    end=self.date_start,
                ).strftime("%Y-%m-%d"),
                "status": "ativa",
                "territory_id": tid,
            })

        for sigla, nome, tipo in MILICIAS:
            area_match = areas[areas["nome"].str.contains(
                sigla.replace("MIL_", "").replace("_", " "), case=False, na=False
            )]
            tid = area_match.iloc[0]["territory_id"] if len(area_match) > 0 else territory_df.iloc[0]["territory_id"]
            rows.append({
                "org_id": f"ORG-{sigla}",
                "nome": nome,
                "tipo": tipo,
                "data_identificacao": self.random_date(
                    start=pd.Timestamp("2010-01-01"),
                    end=self.date_start,
                ).strftime("%Y-%m-%d"),
                "status": "ativa",
                "territory_id": tid,
            })

        # Núcleos locais extras
        n_extra = max(0, self.config["volumes"]["organizations"] - len(rows))
        for i in range(n_extra):
            parent = random.choice(rows)
            rows.append({
                "org_id": f"ORG-NUC-{i+1:03d}",
                "nome": f"Núcleo Local {i+1} ({parent['nome'][:10]})",
                "tipo": "núcleo_local",
                "data_identificacao": self.random_date(
                    start=pd.Timestamp("2015-01-01"),
                    end=self.date_end,
                ).strftime("%Y-%m-%d"),
                "status": random.choices(
                    ["ativa", "desarticulada", "monitorada"],
                    weights=[50, 20, 30], k=1
                )[0],
                "territory_id": random.choice(list(territory_df["territory_id"])),
            })

        df = pd.DataFrame(rows)
        self.save(df, "organization")
        return df


class OrganizationMemberGenerator(BaseGenerator):
    def generate(self) -> pd.DataFrame:
        person_df = self.ctx["person"]
        org_df = self.ctx["organization"]
        crime_cfg = self.config["crime_network"]

        targets = person_df[person_df["is_target"]]
        laranjas = person_df[person_df["is_laranja"]]
        org_ids = list(org_df["org_id"])

        rows = []
        member_idx = 1

        # Targets → membros de organização
        for _, p in targets.iterrows():
            org_id = random.choice(org_ids)
            papel = random.choices(PAPEIS_ORG, weights=PAPEIS_PESOS, k=1)[0]
            status = random.choices(STATUS_MEMBRO, weights=STATUS_PESOS, k=1)[0]
            rows.append({
                "member_id": f"MEM-{member_idx:06d}",
                "org_id": org_id,
                "cpf": p["cpf"],
                "papel": papel,
                "data_ingresso": self.random_date(
                    start=pd.Timestamp("2015-01-01"),
                    end=self.date_end,
                ).strftime("%Y-%m-%d"),
                "data_saida": "",
                "status": status,
                "grau_confianca": random.choices(
                    ["A", "B", "C", "D", "E", "F"],
                    weights=[10, 30, 25, 15, 5, 15], k=1
                )[0],
            })
            member_idx += 1

            # ~15% pertencem a mais de uma organização
            if random.random() < 0.15:
                other_org = random.choice([o for o in org_ids if o != org_id] or org_ids)
                rows.append({
                    "member_id": f"MEM-{member_idx:06d}",
                    "org_id": other_org,
                    "cpf": p["cpf"],
                    "papel": "soldado",
                    "data_ingresso": self.random_date(
                        start=pd.Timestamp("2018-01-01"),
                        end=self.date_end,
                    ).strftime("%Y-%m-%d"),
                    "data_saida": "",
                    "status": status,
                    "grau_confianca": "C",
                })
                member_idx += 1

        # Laranjas → membros com papel=laranja
        for _, p in laranjas.iterrows():
            org_id = random.choice(org_ids)
            rows.append({
                "member_id": f"MEM-{member_idx:06d}",
                "org_id": org_id,
                "cpf": p["cpf"],
                "papel": "laranja",
                "data_ingresso": self.random_date(
                    start=pd.Timestamp("2018-01-01"),
                    end=self.date_end,
                ).strftime("%Y-%m-%d"),
                "data_saida": "",
                "status": "ativo",
                "grau_confianca": random.choice(["C", "D", "E"]),
            })
            member_idx += 1

        df = pd.DataFrame(rows)
        self.save(df, "organization_member")
        return df


class TerritoryControlGenerator(BaseGenerator):
    def generate(self) -> pd.DataFrame:
        territory_df = self.ctx["territory"]
        org_df = self.ctx["organization"]
        dispute_rate = self.config["territory"].get("dispute_rate", 0.15)

        # Territórios com população (bairros e comunidades)
        real_ter = territory_df[territory_df["tipo"].isin(["bairro", "comunidade"])]
        org_ids = list(org_df["org_id"])
        faccao_ids = [o for o in org_ids if not o.startswith("ORG-MIL")]
        milicia_ids = [o for o in org_ids if o.startswith("ORG-MIL")]

        rows = []
        ctrl_idx = 1
        for _, ter in real_ter.iterrows():
            tid = ter["territory_id"]
            zona = ter["zona"]

            # Atribuir organização com base na zona
            if zona == "oeste":
                primary_org = random.choice(milicia_ids) if milicia_ids else random.choice(org_ids)
            elif zona == "baixada":
                primary_org = random.choice(faccao_ids[:2]) if len(faccao_ids) >= 2 else random.choice(org_ids)
            else:
                primary_org = random.choice(faccao_ids) if faccao_ids else random.choice(org_ids)

            rows.append({
                "control_id": f"CTRL-{ctrl_idx:05d}",
                "territory_id": tid,
                "org_id": primary_org,
                "data_inicio": self.random_date(
                    start=pd.Timestamp("2015-01-01"),
                    end=self.date_start,
                ).strftime("%Y-%m-%d"),
                "data_fim": "",
                "tipo_controle": "dominante",
                "grau_confianca": random.choices(
                    ["A", "B", "C"], weights=[20, 50, 30], k=1
                )[0],
            })
            ctrl_idx += 1

            # R1: territórios em disputa — segundo org com tipo_controle=disputado
            if random.random() < dispute_rate:
                rival = random.choice([o for o in org_ids if o != primary_org] or org_ids)
                rows.append({
                    "control_id": f"CTRL-{ctrl_idx:05d}",
                    "territory_id": tid,
                    "org_id": rival,
                    "data_inicio": self.random_date(
                        start=self.date_start,
                        end=self.date_end,
                    ).strftime("%Y-%m-%d"),
                    "data_fim": "",
                    "tipo_controle": "disputado",
                    "grau_confianca": "C",
                })
                ctrl_idx += 1

        df = pd.DataFrame(rows)
        self.save(df, "territory_control")
        return df
