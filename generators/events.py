"""
events.py — Geradores de: police_report, police_report_party, investigation,
arrest, operation, seizure, warrant, wiretap.
"""

from __future__ import annotations

import random

import pandas as pd
from faker import Faker

from generators.base import BaseGenerator
from generators.static import (
    TIPOS_CRIME,
    TIPOS_CRIME_PESOS,
    NOMES_OPERACAO,
)

fake_br = Faker("pt_BR")
fake_br.seed_instance(42)

RESULTADOS_INSPECAO = [
    "irregularidade_confirmada", "sem_irregularidade", "inconcluso",
]


class OperationGenerator(BaseGenerator):
    def generate(self) -> pd.DataFrame:
        n = self.config["volumes"]["operations"]
        org_df = self.ctx["organization"]
        police_unit_df = self.ctx["police_unit"]

        org_ids = list(org_df["org_id"])
        unit_ids = list(police_unit_df["unit_id"])
        nomes = list(NOMES_OPERACAO)
        random.shuffle(nomes)

        rows = []
        for i in range(1, n + 1):
            data_inicio = self.random_date()
            data_fim = data_inicio + pd.Timedelta(days=random.randint(1, 30))
            if data_fim > self.date_end:
                data_fim = self.date_end

            rows.append({
                "operation_id": f"OP-{i:04d}",
                "nome_operacao": nomes[(i - 1) % len(nomes)] + (f" {i // len(nomes) + 1}" if i > len(nomes) else ""),
                "data_inicio": data_inicio.strftime("%Y-%m-%d"),
                "data_fim": data_fim.strftime("%Y-%m-%d"),
                "tipo": random.choices(
                    ["repressao", "inteligencia", "preventiva", "interagencial"],
                    weights=[40, 30, 15, 15], k=1
                )[0],
                "unidade_responsavel_id": random.choice(unit_ids),
                "org_alvo_id": random.choice(org_ids) if random.random() < 0.80 else "",
                "resultado_resumo": random.choice([
                    "Prisões e apreensões bem-sucedidas",
                    "Desarticulação parcial da rede",
                    "Apreensão de drogas e armas",
                    "Cumprimento de mandados",
                    "Monitoramento sem ação direta",
                    "Apreensão de carga roubada",
                    "Resultado negativo — alvos não localizados",
                ]),
            })

        df = pd.DataFrame(rows)
        self.save(df, "operation")
        return df


class PoliceReportGenerator(BaseGenerator):
    def generate(self) -> pd.DataFrame:
        n = self.config["volumes"]["police_reports"]
        territory_df = self.ctx["territory"]
        police_unit_df = self.ctx["police_unit"]

        real_ter = territory_df[territory_df["populacao_estimada"] > 0]
        ter_ids = list(real_ter["territory_id"])
        ter_lats = dict(zip(real_ter["territory_id"], real_ter["latitude_centro"]))
        ter_lons = dict(zip(real_ter["territory_id"], real_ter["longitude_centro"]))
        ter_names = dict(zip(real_ter["territory_id"], real_ter["nome"]))

        # Map territory to nearest police unit
        pu_by_ter = dict(zip(police_unit_df["territory_id"], police_unit_df["unit_id"]))
        default_unit = police_unit_df.iloc[0]["unit_id"]

        rows = []
        for i in range(1, n + 1):
            bairro_id = random.choice(ter_ids)
            tipo_crime = random.choices(TIPOS_CRIME, weights=TIPOS_CRIME_PESOS, k=1)[0]

            data_fato = self.random_datetime()
            data_registro = data_fato + pd.Timedelta(hours=random.randint(0, 48))
            if data_registro > self.date_end:
                data_registro = self.date_end

            lat = ter_lats[bairro_id] + random.uniform(-0.008, 0.008)
            lon = ter_lons[bairro_id] + random.uniform(-0.008, 0.008)

            rows.append({
                "ro_id": f"RO-{i:07d}",
                "numero_ro": f"{random.randint(1, 999):03d}-{data_fato.year:04d}/{random.randint(1, 99999):05d}",
                "data_fato": data_fato.strftime("%Y-%m-%d"),
                "hora_fato": data_fato.strftime("%H:%M"),
                "data_registro": data_registro.strftime("%Y-%m-%d"),
                "tipo_crime": tipo_crime,
                "local_fato": f"{ter_names[bairro_id]}, {fake_br.street_name()}",
                "latitude": round(lat, 6),
                "longitude": round(lon, 6),
                "bairro_id": bairro_id,
                "delegacia_id": pu_by_ter.get(bairro_id, default_unit),
                "narrativa_resumida": f"Registro de {tipo_crime.replace('_', ' ')} na região de {ter_names[bairro_id]}.",
            })

        df = pd.DataFrame(rows)
        self.save(df, "police_report")
        return df


class PoliceReportPartyGenerator(BaseGenerator):
    def generate(self) -> pd.DataFrame:
        ro_df = self.ctx["police_report"]
        person_df = self.ctx["person"]

        targets = person_df[person_df["is_target"]]
        normals = person_df[~person_df["is_target"] & ~person_df["is_laranja"]]
        target_cpfs = list(targets["cpf"])
        normal_cpfs = list(normals["cpf"])

        rows = []
        party_idx = 1
        for _, ro in ro_df.iterrows():
            # Autor (suspeito) — prefer targets
            n_autores = random.choices([1, 2, 3], weights=[60, 30, 10], k=1)[0]
            for _ in range(n_autores):
                cpf = random.choice(target_cpfs) if target_cpfs and random.random() < 0.6 else random.choice(normal_cpfs or target_cpfs)
                rows.append({
                    "party_id": f"RPT-{party_idx:08d}",
                    "ro_id": ro["ro_id"],
                    "cpf": cpf,
                    "papel": "autor",
                })
                party_idx += 1

            # Vítima
            n_vitimas = random.choices([1, 2], weights=[80, 20], k=1)[0]
            for _ in range(n_vitimas):
                cpf = random.choice(normal_cpfs or target_cpfs)
                rows.append({
                    "party_id": f"RPT-{party_idx:08d}",
                    "ro_id": ro["ro_id"],
                    "cpf": cpf,
                    "papel": "vítima",
                })
                party_idx += 1

            # Testemunha (~20% dos ROs)
            if random.random() < 0.20:
                cpf = random.choice(normal_cpfs or target_cpfs)
                rows.append({
                    "party_id": f"RPT-{party_idx:08d}",
                    "ro_id": ro["ro_id"],
                    "cpf": cpf,
                    "papel": "testemunha",
                })
                party_idx += 1

        df = pd.DataFrame(rows)
        self.save(df, "police_report_party")
        return df


class InvestigationGenerator(BaseGenerator):
    def generate(self) -> pd.DataFrame:
        n = self.config["volumes"]["investigations"]
        ro_df = self.ctx["police_report"]
        police_unit_df = self.ctx["police_unit"]

        # Nem todo RO vira inquérito — ~20% viram
        ro_sample = ro_df.sample(n=min(n, len(ro_df)), random_state=self.seed)
        unit_ids = list(police_unit_df["unit_id"])

        rows = []
        for i, (_, ro) in enumerate(ro_sample.iterrows(), start=1):
            data_inst = pd.to_datetime(ro["data_registro"]) + pd.Timedelta(days=random.randint(1, 30))
            if data_inst > self.date_end:
                data_inst = self.date_end

            concluido = random.random() < 0.35
            data_conclusao = ""
            status = random.choices(
                ["em_andamento", "relatado", "arquivado", "remetido_justica"],
                weights=[40, 20, 15, 25], k=1
            )[0]

            if concluido:
                data_conclusao = (data_inst + pd.Timedelta(days=random.randint(30, 365))).strftime("%Y-%m-%d")
                if pd.to_datetime(data_conclusao) > self.date_end:
                    data_conclusao = self.date_end.strftime("%Y-%m-%d")
                status = random.choice(["relatado", "arquivado", "remetido_justica"])

            rows.append({
                "inquerito_id": f"INQ-{i:06d}",
                "numero_procedimento": f"IP-{data_inst.year}-{random.randint(10000, 99999)}",
                "ro_id": ro["ro_id"],
                "delegacia_id": ro.get("delegacia_id", random.choice(unit_ids)),
                "delegado_responsavel": f"Del. {fake_br.last_name()}",
                "data_instauracao": data_inst.strftime("%Y-%m-%d"),
                "data_conclusao": data_conclusao,
                "status": status,
            })

        df = pd.DataFrame(rows)
        self.save(df, "investigation")
        return df


class ArrestGenerator(BaseGenerator):
    def generate(self) -> pd.DataFrame:
        n = self.config["volumes"]["arrests"]
        person_df = self.ctx["person"]
        operation_df = self.ctx["operation"]
        ro_df = self.ctx["police_report"]
        crime_cfg = self.config["crime_network"]
        recidivist_rate = crime_cfg.get("recidivist_rate", 0.15)

        targets = person_df[person_df["is_target"]]
        normals = person_df[~person_df["is_target"] & ~person_df["is_laranja"]]
        target_cpfs = list(targets["cpf"])
        normal_cpfs = list(normals["cpf"])

        op_ids = list(operation_df["operation_id"])
        op_dates = dict(zip(operation_df["operation_id"], pd.to_datetime(operation_df["data_inicio"])))
        ro_ids = list(ro_df["ro_id"])

        # Track arrests for recidivism
        arrest_count: dict[str, int] = {}

        rows = []
        for i in range(1, n + 1):
            # 70% dos presos são alvos
            if target_cpfs and random.random() < 0.70:
                cpf = random.choice(target_cpfs)
            else:
                cpf = random.choice(normal_cpfs or target_cpfs)

            arrest_count[cpf] = arrest_count.get(cpf, 0) + 1

            # Q3: preso durante ou após operação
            linked_op = ""
            if op_ids and random.random() < 0.50:
                linked_op = random.choice(op_ids)
                op_date = op_dates[linked_op]
                data_hora = self.random_datetime(
                    start=op_date,
                    end=op_date + pd.Timedelta(days=7),
                )
            else:
                data_hora = self.random_datetime()

            rows.append({
                "arrest_id": f"ARR-{i:06d}",
                "cpf": cpf,
                "data_hora": data_hora.strftime("%Y-%m-%d %H:%M"),
                "local": f"Operação em campo",
                "tipo": random.choices(
                    ["flagrante", "mandado_judicial", "temporaria", "preventiva"],
                    weights=[40, 30, 15, 15], k=1
                )[0],
                "ro_id": random.choice(ro_ids) if random.random() < 0.80 else "",
                "operation_id": linked_op,
                "situacao": random.choices(
                    ["preso", "solto_audiencia_custodia", "solto_habeas_corpus", "condenado"],
                    weights=[40, 25, 15, 20], k=1
                )[0],
            })

        df = pd.DataFrame(rows)
        self.save(df, "arrest")
        return df


class SeizureGenerator(BaseGenerator):
    def generate(self) -> pd.DataFrame:
        n = self.config["volumes"]["seizures"]
        operation_df = self.ctx["operation"]
        ro_df = self.ctx["police_report"]

        op_ids = list(operation_df["operation_id"])
        ro_ids = list(ro_df["ro_id"])

        tipos = ["droga", "arma", "munição", "dinheiro", "veículo", "mercadoria", "documento", "dispositivo"]
        pesos = [25, 20, 10, 15, 8, 10, 5, 7]

        rows = []
        for i in range(1, n + 1):
            tipo = random.choices(tipos, weights=pesos, k=1)[0]

            descricao_map = {
                "droga": random.choice(["Cocaína", "Maconha", "Crack", "Haxixe", "Skunk"]),
                "arma": random.choice(["Pistola 9mm", "Revólver .38", "Fuzil AR-15", "Submetralhadora", "Espingarda"]),
                "munição": random.choice(["Munição 9mm", "Munição .38", "Munição 5.56", "Munição .40"]),
                "dinheiro": "Dinheiro em espécie",
                "veículo": random.choice(["Veículo roubado", "Veículo clonado", "Motocicleta"]),
                "mercadoria": random.choice(["Eletrônicos", "Cigarros", "Combustível", "Medicamentos"]),
                "documento": random.choice(["Documentos falsos", "Notas fiscais frias", "RG/CPF falso"]),
                "dispositivo": random.choice(["Celular", "Notebook", "HD externo", "Tablet"]),
            }

            unidade_map = {
                "droga": "kg", "arma": "unidade", "munição": "unidade",
                "dinheiro": "R$", "veículo": "unidade", "mercadoria": "unidade",
                "documento": "unidade", "dispositivo": "unidade",
            }

            qtd_ranges = {
                "droga": (0.1, 500), "arma": (1, 30), "munição": (5, 5000),
                "dinheiro": (1000, 500000), "veículo": (1, 5), "mercadoria": (1, 100),
                "documento": (1, 50), "dispositivo": (1, 20),
            }

            low, high = qtd_ranges[tipo]
            qtd = round(random.uniform(low, high), 1)
            valor = round(qtd * random.uniform(10, 1000), 2) if tipo != "dinheiro" else qtd

            rows.append({
                "seizure_id": f"SEZ-{i:06d}",
                "operation_id": random.choice(op_ids) if random.random() < 0.70 else "",
                "ro_id": random.choice(ro_ids),
                "tipo": tipo,
                "descricao": descricao_map[tipo],
                "quantidade": qtd,
                "unidade": unidade_map[tipo],
                "valor_estimado": round(valor, 2),
                "data": self.random_date().strftime("%Y-%m-%d"),
            })

        df = pd.DataFrame(rows)
        self.save(df, "seizure")
        return df


class WarrantGenerator(BaseGenerator):
    def generate(self) -> pd.DataFrame:
        n = self.config["volumes"]["warrants"]
        person_df = self.ctx["person"]
        investigation_df = self.ctx["investigation"]

        targets = person_df[person_df["is_target"]]
        target_cpfs = list(targets["cpf"])
        inq_ids = list(investigation_df["inquerito_id"])

        tipos = [
            "busca_apreensao", "prisao_preventiva", "prisao_temporaria",
            "conducao_coercitiva", "quebra_sigilo_telefonico", "quebra_sigilo_bancario",
        ]
        pesos = [30, 20, 15, 10, 15, 10]

        rows = []
        for i in range(1, n + 1):
            tipo = random.choices(tipos, weights=pesos, k=1)[0]
            cpf_alvo = random.choice(target_cpfs) if target_cpfs else person_df.sample(1).iloc[0]["cpf"]
            inq_id = random.choice(inq_ids) if inq_ids else ""

            data_exp = self.random_date()
            # Q5: cumprimento >= expedição
            cumprido = random.random() < 0.70
            data_cumpr = ""
            status = "pendente"
            if cumprido:
                data_cumpr = (data_exp + pd.Timedelta(days=random.randint(1, 60))).strftime("%Y-%m-%d")
                if pd.to_datetime(data_cumpr) > self.date_end:
                    data_cumpr = self.date_end.strftime("%Y-%m-%d")
                status = "cumprido"
            else:
                status = random.choices(
                    ["pendente", "vencido", "revogado"],
                    weights=[50, 30, 20], k=1
                )[0]

            rows.append({
                "warrant_id": f"MAN-{i:06d}",
                "tipo": tipo,
                "cpf_alvo": cpf_alvo,
                "inquerito_id": inq_id,
                "data_expedicao": data_exp.strftime("%Y-%m-%d"),
                "data_cumprimento": data_cumpr,
                "status": status,
                "juizo": f"{random.randint(1, 50)}ª Vara Criminal - TJRJ",
            })

        df = pd.DataFrame(rows)
        self.save(df, "warrant")
        return df


class WiretapGenerator(BaseGenerator):
    """R2: interceptação exige mandado de quebra_sigilo_telefonico cumprido."""

    def generate(self) -> pd.DataFrame:
        warrant_df = self.ctx["warrant"]
        phone_df = self.ctx["phone_line"]
        person_df = self.ctx["person"]

        # R2: apenas mandados de quebra de sigilo telefônico cumpridos
        sigilo_warrants = warrant_df[
            (warrant_df["tipo"] == "quebra_sigilo_telefonico") &
            (warrant_df["status"] == "cumprido")
        ]

        phone_by_cpf = phone_df.groupby("cpf_titular")["phone_id"].apply(list).to_dict()

        rows = []
        wiretap_idx = 1
        for _, w in sigilo_warrants.iterrows():
            cpf = w["cpf_alvo"]
            phones = phone_by_cpf.get(cpf, [])
            if not phones:
                continue

            phone_id = random.choice(phones)
            data_cumpr = pd.to_datetime(w["data_cumprimento"])

            data_inicio = data_cumpr
            data_fim = data_inicio + pd.Timedelta(days=random.randint(15, 90))
            if data_fim > self.date_end:
                data_fim = self.date_end

            rows.append({
                "wiretap_id": f"WTP-{wiretap_idx:05d}",
                "warrant_id": w["warrant_id"],
                "phone_id": phone_id,
                "data_inicio": data_inicio.strftime("%Y-%m-%d"),
                "data_fim": data_fim.strftime("%Y-%m-%d"),
                "n_chamadas_interceptadas": random.randint(10, 500),
                "resumo_relevancia": random.choice([
                    "Conversas sobre logística de entorpecentes",
                    "Menções a transferências financeiras suspeitas",
                    "Coordenação de ações criminosas",
                    "Discussão sobre pontos de venda",
                    "Planejamento de roubo de carga",
                    "Referências a membros de organização",
                ]),
            })
            wiretap_idx += 1

        df = pd.DataFrame(rows)
        self.save(df, "wiretap")
        return df
