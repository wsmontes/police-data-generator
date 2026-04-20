"""
evidence.py — Geradores de: evidence, chain_of_custody, source_assessment, intel_report.
"""

from __future__ import annotations

import random

import pandas as pd
from faker import Faker

from generators.base import BaseGenerator

fake_br = Faker("pt_BR")
fake_br.seed_instance(42)

TIPOS_EVIDENCIA = ["documento", "imagem", "vídeo", "áudio", "objeto", "digital"]
TIPOS_EVIDENCIA_PESOS = [20, 20, 15, 10, 15, 20]

CLASSIFICACOES_SIGILO = ["ostensivo", "reservado", "confidencial", "secreto"]
CLASSIFICACOES_PESOS = [50, 25, 15, 10]

ETAPAS_CUSTODIA = ["coleta", "transporte", "armazenamento", "analise", "devolucao"]

# DNISP TAD
GRAUS_IDONEIDADE = ["A", "B", "C", "D", "E", "F"]
GRAUS_FIDEDIGNIDADE = ["1", "2", "3", "4", "5", "6"]

TIPOS_RELATORIO = ["informacao", "apreciacao", "estimativa", "relatorio_tecnico"]


class EvidenceGenerator(BaseGenerator):
    def generate(self) -> pd.DataFrame:
        n = self.config["volumes"]["evidences"]
        ro_df = self.ctx["police_report"]
        operation_df = self.ctx.get("operation")

        ro_ids = list(ro_df["ro_id"])
        op_ids = list(operation_df["operation_id"]) if operation_df is not None else []

        rows = []
        for i in range(1, n + 1):
            tipo = random.choices(TIPOS_EVIDENCIA, weights=TIPOS_EVIDENCIA_PESOS, k=1)[0]
            classificacao = random.choices(
                CLASSIFICACOES_SIGILO, weights=CLASSIFICACOES_PESOS, k=1
            )[0]

            descricao_map = {
                "documento": random.choice([
                    "Nota fiscal apreendida", "Contrato social",
                    "Documento de identidade falso", "Recibo de transferência",
                ]),
                "imagem": random.choice([
                    "Foto de local de crime", "Imagem de câmera de segurança",
                    "Screenshot de conversa", "Foto de placa de veículo",
                ]),
                "vídeo": random.choice([
                    "Gravação de câmera de segurança", "Vídeo de drone",
                    "Filmagem de operação policial",
                ]),
                "áudio": random.choice([
                    "Gravação de interceptação telefônica",
                    "Áudio de depoimento",
                ]),
                "objeto": random.choice([
                    "Arma de fogo apreendida", "Droga apreendida",
                    "Dinheiro em espécie", "Balança de precisão",
                ]),
                "digital": random.choice([
                    "Extração de celular", "Dados de HD",
                    "Registros de aplicativo", "Dump de WhatsApp",
                ]),
            }

            rows.append({
                "evidence_id": f"EVD-{i:06d}",
                "tipo": tipo,
                "descricao": descricao_map[tipo],
                "ro_id": random.choice(ro_ids),
                "operation_id": random.choice(op_ids) if op_ids and random.random() < 0.40 else "",
                "data_coleta": self.random_date().strftime("%Y-%m-%d"),
                "local_coleta": f"Local de operação",
                "classificacao_sigilo": classificacao,
            })

        df = pd.DataFrame(rows)
        self.save(df, "evidence")
        return df


class ChainOfCustodyGenerator(BaseGenerator):
    """R4: evidências com sigilo != ostensivo têm >= 1 registro de custódia."""

    def generate(self) -> pd.DataFrame:
        evidence_df = self.ctx["evidence"]

        rows = []
        custody_idx = 1
        for _, evd in evidence_df.iterrows():
            # R4: evidências sigilosas obrigatoriamente têm cadeia de custódia
            is_sigiloso = evd["classificacao_sigilo"] != "ostensivo"
            if not is_sigiloso and random.random() > 0.30:
                continue

            n_etapas = random.randint(2, 5)
            dt = pd.to_datetime(evd["data_coleta"])
            for j in range(n_etapas):
                etapa = ETAPAS_CUSTODIA[min(j, len(ETAPAS_CUSTODIA) - 1)]
                rows.append({
                    "custody_id": f"CUS-{custody_idx:07d}",
                    "evidence_id": evd["evidence_id"],
                    "etapa": etapa,
                    "responsavel": f"Ag. {fake_br.last_name()}",
                    "data_hora": (dt + pd.Timedelta(hours=random.randint(1, 24) * (j + 1))).strftime("%Y-%m-%d %H:%M"),
                    "local": random.choice([
                        "Delegacia", "Laboratório", "Depósito central",
                        "Sala de evidências", "Perícia",
                    ]),
                    "observacao": random.choice([
                        "Recebido e conferido",
                        "Lacrado e armazenado",
                        "Encaminhado para análise",
                        "Devolvido ao responsável",
                        "",
                    ]),
                })
                custody_idx += 1

        df = pd.DataFrame(rows)
        self.save(df, "chain_of_custody")
        return df


class SourceAssessmentGenerator(BaseGenerator):
    """Avaliação TAD (DNISP) para entidades chave."""

    def generate(self) -> pd.DataFrame:
        person_df = self.ctx["person"]
        org_df = self.ctx["organization"]
        gov_cfg = self.config.get("governance", {})
        tad = gov_cfg.get("tad_distribution", {})

        # Build weighted TAD pairs
        tad_pairs = []
        tad_weights = []
        for pair, weight in tad.items():
            tad_pairs.append(pair)
            tad_weights.append(weight)

        if not tad_pairs:
            tad_pairs = ["B2", "C3"]
            tad_weights = [0.5, 0.5]

        rows = []
        ass_idx = 1

        # Assessments para targets
        targets = person_df[person_df["is_target"]]
        for _, p in targets.iterrows():
            pair = random.choices(tad_pairs, weights=tad_weights, k=1)[0]
            idoneidade = pair[0]
            fidedignidade = pair[1]

            rows.append({
                "assessment_id": f"TAD-{ass_idx:06d}",
                "entidade_ref": p["cpf"],
                "tipo_entidade": "person",
                "grau_idoneidade": idoneidade,
                "grau_fidedignidade": fidedignidade,
                "avaliador": f"Analista {fake_br.last_name()}",
                "data_avaliacao": self.random_date().strftime("%Y-%m-%d"),
                "justificativa": random.choice([
                    "Informação verificada em múltiplas fontes",
                    "Fonte nova, sem histórico de confiabilidade",
                    "Informação parcialmente confirmada",
                    "Dado contraditório com outras fontes",
                    "Informação coerente com padrão conhecido",
                ]),
            })
            ass_idx += 1

        # Assessments para organizações
        for _, org in org_df.iterrows():
            pair = random.choices(tad_pairs, weights=tad_weights, k=1)[0]
            rows.append({
                "assessment_id": f"TAD-{ass_idx:06d}",
                "entidade_ref": org["org_id"],
                "tipo_entidade": "organization",
                "grau_idoneidade": pair[0],
                "grau_fidedignidade": pair[1],
                "avaliador": f"Analista {fake_br.last_name()}",
                "data_avaliacao": self.random_date().strftime("%Y-%m-%d"),
                "justificativa": random.choice([
                    "Estrutura organizacional confirmada por inteligência",
                    "Vínculo territorial documentado",
                    "Informação de informante não corroborada",
                    "Dados de interceptação confirmam atividade",
                ]),
            })
            ass_idx += 1

        df = pd.DataFrame(rows)
        self.save(df, "source_assessment")
        return df


class IntelReportGenerator(BaseGenerator):
    def generate(self) -> pd.DataFrame:
        investigation_df = self.ctx["investigation"]
        operation_df = self.ctx.get("operation")

        inq_ids = list(investigation_df["inquerito_id"])
        op_ids = list(operation_df["operation_id"]) if operation_df is not None else []

        # ~1 report per 3 investigations + 2 per operation
        n_reports = len(inq_ids) // 3 + len(op_ids) * 2

        rows = []
        for i in range(1, n_reports + 1):
            tipo = random.choice(TIPOS_RELATORIO)
            classificacao = random.choices(
                CLASSIFICACOES_SIGILO, weights=[30, 30, 25, 15], k=1
            )[0]

            rows.append({
                "report_id": f"RINT-{i:06d}",
                "tipo": tipo,
                "classificacao_sigilo": classificacao,
                "data_producao": self.random_date().strftime("%Y-%m-%d"),
                "analista": f"Analista {fake_br.last_name()}",
                "resumo": random.choice([
                    "Análise de rede identificou novos elos entre organização e empresas de fachada",
                    "Cruzamento CDR/ERB confirmou presença de alvo em local de crime",
                    "Fluxo financeiro compatível com lavagem de dinheiro detectado",
                    "Mapeamento territorial atualizado com novas disputas",
                    "Relatório técnico de extração de dispositivo digital",
                    "Análise de reincidência criminal indica padrão organizado",
                    "Monitoramento de interceptação revela planejamento de roubo de carga",
                ]),
                "inquerito_id": random.choice(inq_ids) if random.random() < 0.60 else "",
                "operation_id": random.choice(op_ids) if op_ids and random.random() < 0.40 else "",
            })

        df = pd.DataFrame(rows)
        self.save(df, "intel_report")
        return df
