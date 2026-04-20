"""
people.py — Geradores de: person, person_alias, person_role.
"""

from __future__ import annotations

import random

import pandas as pd
from faker import Faker

from generators.base import BaseGenerator

fake_br = Faker("pt_BR")
fake_br.seed_instance(42)

_HONORIFICOS = ("Sr. ", "Sra. ", "Dr. ", "Dra. ", "Prof. ", "Profa. ", "Srta. ")

VULGOS_POOL = [
    "Zé Pequeno", "Marcola", "Gordo", "Neguinho", "Playboy", "Tio Patinhas",
    "BH", "Dentinho", "Negão", "Bruxo", "Dedo de Ouro", "Barba",
    "Mago", "Careca", "Galego", "Magrão", "Baixinho", "Bigode",
    "Coroa", "Tripa", "Xuxa", "Mãozinha", "Pezão", "Foguinho",
    "Ligeirinho", "Baiano", "Caveira", "Pirata", "Cabelo", "Pantera",
    "Japonês", "Alemão", "Índio", "Paraíba", "Carioca", "Mineiro",
    "Tião", "Bidu", "Catatau", "Peninha", "Tatu", "Urso",
]

PAPEIS_INVESTIGACAO = [
    "suspeito", "vítima", "testemunha", "informante",
    "laranja", "operador_logístico", "alvo_mandado",
]


def _nome_limpo() -> str:
    nome = fake_br.name()
    for h in _HONORIFICOS:
        if nome.startswith(h):
            nome = nome[len(h):]
            break
    return nome


class PersonGenerator(BaseGenerator):
    def generate(self) -> pd.DataFrame:
        n = self.config["volumes"]["persons"]
        crime_cfg = self.config["crime_network"]
        target_rate = crime_cfg["target_rate"]
        laranja_rate = crime_cfg["laranja_rate"]

        territory_df = self.ctx["territory"]
        real_territories = territory_df[territory_df["populacao_estimada"] > 0]
        bairro_ids = list(real_territories["territory_id"])
        renda_map = dict(zip(real_territories["territory_id"], real_territories["renda_media"]))

        n_targets = int(n * target_rate)
        n_laranjas = int(n * laranja_rate)

        rows = []
        cpfs_seen = set()
        for i in range(n):
            cpf = fake_br.cpf()
            while cpf in cpfs_seen:
                cpf = fake_br.cpf()
            cpfs_seen.add(cpf)

            bairro_id = random.choice(bairro_ids)
            base_renda = renda_map.get(bairro_id, 2000)

            is_target = i < n_targets
            is_laranja = (n_targets <= i < n_targets + n_laranjas)

            if is_laranja:
                # N2: laranjas têm renda baixa
                renda = round(random.uniform(800, 2_500), 2)
            elif is_target:
                renda = round(random.uniform(1_000, base_renda * 1.2), 2)
            else:
                renda = round(random.gauss(base_renda, base_renda * 0.3), 2)
                renda = max(renda, 800)

            rows.append({
                "cpf": cpf,
                "nome": _nome_limpo(),
                "data_nascimento": fake_br.date_of_birth(
                    minimum_age=18, maximum_age=70
                ).strftime("%Y-%m-%d"),
                "sexo": random.choices(["M", "F"], weights=[60, 40], k=1)[0],
                "nome_mae": _nome_limpo(),
                "bairro_id": bairro_id,
                "renda_declarada": renda,
                "is_target": is_target,
                "is_laranja": is_laranja,
            })

        df = pd.DataFrame(rows)
        self.save(
            df.drop(columns=["is_target", "is_laranja"]),
            "person",
        )
        return df


class PersonAliasGenerator(BaseGenerator):
    def generate(self) -> pd.DataFrame:
        person_df = self.ctx["person"]
        targets = person_df[person_df["is_target"]]

        rows = []
        alias_idx = 1
        vulgo_pool = list(VULGOS_POOL)
        random.shuffle(vulgo_pool)
        vi = 0

        for _, p in targets.iterrows():
            # ~60% dos alvos têm vulgo
            if random.random() < 0.60:
                n_vulgos = random.choices([1, 2], weights=[80, 20], k=1)[0]
                for _ in range(n_vulgos):
                    vulgo = vulgo_pool[vi % len(vulgo_pool)]
                    vi += 1
                    rows.append({
                        "alias_id": f"ALIAS-{alias_idx:05d}",
                        "cpf": p["cpf"],
                        "vulgo": vulgo,
                        "fonte": random.choice([
                            "interceptação", "informante", "RO",
                            "redes_sociais", "depoimento",
                        ]),
                    })
                    alias_idx += 1

        df = pd.DataFrame(rows)
        self.save(df, "person_alias")
        return df
