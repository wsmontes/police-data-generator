"""
companies.py — Geradores de: company, company_partner.

Vínculos:
- Empresas de fachada ligadas a organizações criminosas
- Laranjas aparecem como sócios
- Shell companies compartilham endereço/sócios (shell_company_ring)
"""

from __future__ import annotations

import random

import pandas as pd
from faker import Faker

from generators.base import BaseGenerator
from generators.static import (
    CNAES_FACHADA,
    CNAES_LEGITIMAS,
    QUALIFICACOES_QSA,
    raw_cnae,
)

fake_br = Faker("pt_BR")
fake_br.seed_instance(42)

SITUACOES = ["ATIVA", "BAIXADA", "SUSPENSA", "INAPTA"]
PORTES = ["MEI", "ME", "EPP", "MEDIO", "GRANDE"]
_SUFIXOS_PJ = (" Ltda.", " S.A.", " S/A", " - ME", " - EI", " e Filhos", " & Cia.")
_SUFIXOS_CHECK = ("ltda", "s.a", "s/a", "filhos", "- me", "- ei")


def _razao_social() -> str:
    nome = fake_br.company()
    if not any(s in nome.lower() for s in _SUFIXOS_CHECK):
        nome += random.choice(_SUFIXOS_PJ)
    return nome


def _random_percentages(n: int) -> list[float]:
    if n == 1:
        return [100.0]
    weights = [random.uniform(1, 5) for _ in range(n)]
    total = sum(weights)
    parts = [round(w / total * 100, 2) for w in weights]
    parts[-1] = round(100.0 - sum(parts[:-1]), 2)
    return parts


class CompanyGenerator(BaseGenerator):
    def generate(self) -> pd.DataFrame:
        n_companies = self.config["volumes"]["companies"]
        fraud_cfg = self.config["fraud_patterns"]
        shell_pct = fraud_cfg.get("shell_company_ring_pct", 0.25)

        person_df = self.ctx["person"]
        territory_df = self.ctx["territory"]
        org_member_df = self.ctx["organization_member"]

        targets = person_df[person_df["is_target"]]
        laranjas = person_df[person_df["is_laranja"]]
        normals = person_df[~person_df["is_target"] & ~person_df["is_laranja"]]

        real_ter = territory_df[territory_df["populacao_estimada"] > 0]
        bairros = list(real_ter["nome"])

        n_shell = int(n_companies * shell_pct)
        n_legit = n_companies - n_shell

        company_rows = []
        partner_rows = []

        # ---- Empresas de fachada (shell) ----
        # Shell companies compartilham endereço e sócios (padrão shell_company_ring)
        shell_ring_size = random.randint(3, 5)
        ring_address = f"Rua {fake_br.street_name()}, {random.randint(1, 999)}"
        ring_bairro = random.choice(bairros)
        laranja_cpfs = list(laranjas["cpf"])
        laranja_names = dict(zip(laranjas["cpf"], laranjas["nome"]))

        for i in range(n_shell):
            cnpj = fake_br.cnpj()
            cnae = random.choice(CNAES_FACHADA)
            data_abertura = self.random_date(
                start=pd.Timestamp("2018-01-01"),
                end=self.date_end,
            )

            # Q4: empresas de fachada — capital incompatível com movimentação
            capital = round(random.uniform(1_000, 50_000), 2)

            # Shell ring: primeiras N empresas compartilham endereço
            if i < shell_ring_size:
                endereco = ring_address
                bairro = ring_bairro
            else:
                endereco = f"Rua {fake_br.street_name()}, {random.randint(1, 9999)}"
                bairro = random.choice(bairros)

            company_rows.append({
                "cnpj": cnpj,
                "razao_social": _razao_social(),
                "nome_fantasia": fake_br.company() if random.random() < 0.6 else "",
                "cnae_principal": raw_cnae(cnae[0]),
                "capital_social": capital,
                "porte": random.choices(PORTES, weights=[30, 40, 20, 8, 2], k=1)[0],
                "situacao_cadastral": random.choices(
                    SITUACOES, weights=[60, 15, 15, 10], k=1
                )[0],
                "data_abertura": data_abertura.strftime("%Y-%m-%d"),
                "endereco": endereco,
                "bairro": bairro,
                "municipio": "Rio de Janeiro",
                "uf": "RJ",
                "is_shell": True,
            })

            # Sócios: laranjas + eventualmente target
            n_socios = random.randint(1, 3)
            percs = _random_percentages(n_socios)
            for j in range(n_socios):
                if j == 0 and laranja_cpfs:
                    cpf_val = random.choice(laranja_cpfs)
                    nome_val = laranja_names.get(cpf_val, "")
                elif not targets.empty:
                    row = targets.sample(1).iloc[0]
                    cpf_val = row["cpf"]
                    nome_val = row["nome"]
                else:
                    row = normals.sample(1).iloc[0]
                    cpf_val = row["cpf"]
                    nome_val = row["nome"]

                partner_rows.append({
                    "cnpj": cnpj,
                    "cpf": cpf_val,
                    "nome": nome_val,
                    "qualificacao": random.choice(QUALIFICACOES_QSA),
                    "percentual_participacao": percs[j],
                    "data_entrada": data_abertura.strftime("%Y-%m-%d"),
                })

        # ---- Empresas legítimas ----
        for i in range(n_legit):
            cnpj = fake_br.cnpj()
            cnae = random.choice(CNAES_LEGITIMAS + CNAES_FACHADA)
            data_abertura = self.random_date(
                start=pd.Timestamp("2000-01-01"),
                end=self.date_end,
            )
            capital = round(random.uniform(10_000, 5_000_000), 2)

            company_rows.append({
                "cnpj": cnpj,
                "razao_social": _razao_social(),
                "nome_fantasia": fake_br.company() if random.random() < 0.7 else "",
                "cnae_principal": raw_cnae(cnae[0]),
                "capital_social": capital,
                "porte": random.choices(PORTES, weights=[5, 25, 35, 25, 10], k=1)[0],
                "situacao_cadastral": random.choices(
                    SITUACOES, weights=[85, 5, 5, 5], k=1
                )[0],
                "data_abertura": data_abertura.strftime("%Y-%m-%d"),
                "endereco": f"Rua {fake_br.street_name()}, {random.randint(1, 9999)}",
                "bairro": random.choice(bairros),
                "municipio": "Rio de Janeiro",
                "uf": "RJ",
                "is_shell": False,
            })

            n_socios = random.choices([1, 2, 3], weights=[30, 50, 20], k=1)[0]
            percs = _random_percentages(n_socios)
            for j in range(n_socios):
                row = normals.sample(1).iloc[0] if not normals.empty else person_df.sample(1).iloc[0]
                partner_rows.append({
                    "cnpj": cnpj,
                    "cpf": row["cpf"],
                    "nome": row["nome"],
                    "qualificacao": random.choice(QUALIFICACOES_QSA),
                    "percentual_participacao": percs[j],
                    "data_entrada": data_abertura.strftime("%Y-%m-%d"),
                })

        company_df = pd.DataFrame(company_rows)
        partner_df = pd.DataFrame(partner_rows)

        self.save(company_df.drop(columns=["is_shell"]), "company")
        self.save(partner_df, "company_partner")
        return company_df
