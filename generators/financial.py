"""
financial.py — Geradores de: bank_account, pix_key, financial_transaction, suspicious_report.

Padrões de fraude:
- financial_layering: 3+ camadas de contas de passagem
- pix_smurfing: dezenas de PIX < R$2k
- Contas de passagem: recebe e transfere em < 24h
"""

from __future__ import annotations

import random

import pandas as pd
from faker import Faker

from generators.base import BaseGenerator
from generators.static import BANCOS, BANCOS_PESOS

fake_br = Faker("pt_BR")
fake_br.seed_instance(42)

TIPOS_CONTA = ["corrente", "poupança", "pagamento", "digital"]
TIPOS_PIX = ["cpf", "email", "telefone", "aleatoria"]


class BankAccountGenerator(BaseGenerator):
    def generate(self) -> pd.DataFrame:
        n = self.config["volumes"]["bank_accounts"]
        person_df = self.ctx["person"]
        company_df = self.ctx["company"]

        targets = person_df[person_df["is_target"]]
        laranjas = person_df[person_df["is_laranja"]]
        target_cpfs = set(targets["cpf"])
        laranja_cpfs = set(laranjas["cpf"])

        # Pool: persons + some companies
        person_pool = list(person_df["cpf"])
        company_cnpjs = list(company_df["cnpj"])

        rows = []
        for i in range(1, n + 1):
            # 80% pessoa física, 20% empresa
            if random.random() < 0.80 or not company_cnpjs:
                cpf_cnpj = random.choice(person_pool)
                # Alvos e laranjas têm mais contas
                if random.random() < 0.3 and target_cpfs:
                    cpf_cnpj = random.choice(list(target_cpfs))
                elif random.random() < 0.1 and laranja_cpfs:
                    cpf_cnpj = random.choice(list(laranja_cpfs))
            else:
                cpf_cnpj = random.choice(company_cnpjs)

            banco_idx = random.choices(range(len(BANCOS)), weights=BANCOS_PESOS, k=1)[0]
            banco_code, banco_nome = BANCOS[banco_idx]

            status = random.choices(
                ["ativa", "bloqueada", "encerrada"],
                weights=[85, 10, 5], k=1
            )[0]

            # Contas de alvos têm maior chance de bloqueio
            if cpf_cnpj in target_cpfs and random.random() < 0.20:
                status = "bloqueada"

            rows.append({
                "account_id": f"ACC-{i:06d}",
                "cpf_cnpj": cpf_cnpj,
                "banco_codigo": banco_code,
                "banco_nome": banco_nome,
                "agencia": f"{random.randint(1, 9999):04d}",
                "conta": f"{random.randint(10000, 9999999):07d}-{random.randint(0, 9)}",
                "tipo": random.choice(TIPOS_CONTA),
                "data_abertura": self.random_date(
                    start=pd.Timestamp("2015-01-01"),
                    end=self.date_end,
                ).strftime("%Y-%m-%d"),
                "status": status,
            })

        df = pd.DataFrame(rows)
        self.save(df, "bank_account")
        return df


class PixKeyGenerator(BaseGenerator):
    def generate(self) -> pd.DataFrame:
        account_df = self.ctx["bank_account"]

        rows = []
        pix_idx = 1
        for _, acc in account_df.iterrows():
            # ~70% das contas ativas têm chave PIX
            if acc["status"] == "encerrada":
                continue
            if random.random() > 0.70:
                continue

            n_keys = random.choices([1, 2, 3], weights=[60, 30, 10], k=1)[0]
            for _ in range(n_keys):
                tipo_chave = random.choice(TIPOS_PIX)
                if tipo_chave == "cpf":
                    chave = acc["cpf_cnpj"]
                elif tipo_chave == "email":
                    chave = fake_br.email()
                elif tipo_chave == "telefone":
                    chave = fake_br.phone_number()
                else:
                    chave = f"{random.randint(10000000, 99999999):08d}-{random.randint(1000, 9999)}"

                rows.append({
                    "pix_id": f"PIX-{pix_idx:06d}",
                    "chave": chave,
                    "tipo_chave": tipo_chave,
                    "cpf_cnpj": acc["cpf_cnpj"],
                    "account_id": acc["account_id"],
                })
                pix_idx += 1

        df = pd.DataFrame(rows)
        self.save(df, "pix_key")
        return df


class FinancialTransactionGenerator(BaseGenerator):
    def generate(self) -> pd.DataFrame:
        account_df = self.ctx["bank_account"]
        person_df = self.ctx["person"]
        company_df = self.ctx["company"]
        fraud_cfg = self.config["fraud_patterns"]

        target_cpfs = set(person_df[person_df["is_target"]]["cpf"])
        laranja_cpfs = set(person_df[person_df["is_laranja"]]["cpf"])
        shell_cnpjs = set(company_df[company_df["is_shell"]]["cnpj"])

        active_accounts = account_df[account_df["status"] != "encerrada"]
        acc_ids = list(active_accounts["account_id"])
        acc_cpf = dict(zip(active_accounts["account_id"], active_accounts["cpf_cnpj"]))

        # Group accounts by owner for layering
        target_accounts = [a for a in acc_ids if acc_cpf.get(a, "") in target_cpfs]
        laranja_accounts = [a for a in acc_ids if acc_cpf.get(a, "") in laranja_cpfs]
        shell_accounts = [a for a in acc_ids if acc_cpf.get(a, "") in shell_cnpjs]
        normal_accounts = [a for a in acc_ids if a not in target_accounts + laranja_accounts + shell_accounts]

        months = self.monthly_dates()
        layering_pct = fraud_cfg.get("financial_layering_pct", 0.20)
        smurfing_pct = fraud_cfg.get("pix_smurfing_pct", 0.15)

        rows = []
        tx_idx = 1

        for month in months:
            # Normal transactions
            n_normal = len(normal_accounts) * 2
            for _ in range(min(n_normal, 500)):
                from_acc = random.choice(normal_accounts) if normal_accounts else random.choice(acc_ids)
                to_acc = random.choice(acc_ids)
                while to_acc == from_acc:
                    to_acc = random.choice(acc_ids)

                dt = month + pd.Timedelta(
                    days=random.randint(0, 27),
                    hours=random.randint(6, 22),
                    minutes=random.randint(0, 59),
                )

                rows.append({
                    "transaction_id": f"TX-{tx_idx:09d}",
                    "from_account_id": from_acc,
                    "to_account_id": to_acc,
                    "valor": round(random.uniform(50, 15_000), 2),
                    "data_hora": dt.strftime("%Y-%m-%d %H:%M:%S"),
                    "tipo": random.choices(
                        ["pix", "ted", "doc", "saque", "deposito"],
                        weights=[50, 20, 5, 15, 10], k=1
                    )[0],
                    "descricao": random.choice([
                        "Pagamento", "Transferência", "Salário",
                        "Fornecedor", "Aluguel", "Serviço",
                    ]),
                    "_is_suspicious": False,
                })
                tx_idx += 1

            # Suspicious: layering (target → laranja → shell → destino)
            n_layering = int(len(target_accounts) * layering_pct * 0.3)
            for _ in range(min(n_layering, 20)):
                if not target_accounts or not laranja_accounts:
                    break
                chain = []
                chain.append(random.choice(target_accounts))
                if laranja_accounts:
                    chain.append(random.choice(laranja_accounts))
                if shell_accounts:
                    chain.append(random.choice(shell_accounts))
                chain.append(random.choice(acc_ids))

                base_valor = round(random.uniform(5_000, 80_000), 2)
                dt = month + pd.Timedelta(days=random.randint(0, 27))

                for j in range(len(chain) - 1):
                    dt_hop = dt + pd.Timedelta(hours=random.randint(1, 23))
                    rows.append({
                        "transaction_id": f"TX-{tx_idx:09d}",
                        "from_account_id": chain[j],
                        "to_account_id": chain[j + 1],
                        "valor": round(base_valor * random.uniform(0.95, 1.05), 2),
                        "data_hora": dt_hop.strftime("%Y-%m-%d %H:%M:%S"),
                        "tipo": "pix",
                        "descricao": random.choice([
                            "Pagamento serviço", "Consultoria", "Comissão",
                        ]),
                        "_is_suspicious": True,
                    })
                    tx_idx += 1
                    dt = dt_hop

            # Suspicious: PIX smurfing (many small PIX from targets)
            n_smurf = int(len(target_accounts) * smurfing_pct * 0.2)
            for _ in range(min(n_smurf, 15)):
                if not target_accounts:
                    break
                from_acc = random.choice(target_accounts)
                n_micro = random.randint(5, 15)
                dt_base = month + pd.Timedelta(days=random.randint(0, 27))

                for k in range(n_micro):
                    to_acc = random.choice(laranja_accounts or acc_ids)
                    dt_s = dt_base + pd.Timedelta(minutes=random.randint(1, 120) * k)
                    rows.append({
                        "transaction_id": f"TX-{tx_idx:09d}",
                        "from_account_id": from_acc,
                        "to_account_id": to_acc,
                        "valor": round(random.uniform(200, 1_950), 2),
                        "data_hora": dt_s.strftime("%Y-%m-%d %H:%M:%S"),
                        "tipo": "pix",
                        "descricao": "Transferência",
                        "_is_suspicious": True,
                    })
                    tx_idx += 1

        df = pd.DataFrame(rows)
        self.save(df.drop(columns=["_is_suspicious"]), "financial_transaction")
        return df


class SuspiciousReportGenerator(BaseGenerator):
    """Alertas COAF / RIF gerados a partir de transações suspeitas."""

    def generate(self) -> pd.DataFrame:
        tx_df = self.ctx["financial_transaction"]
        account_df = self.ctx["bank_account"]
        person_df = self.ctx["person"]
        ext_cfg = self.config.get("external", {})
        coaf_rate = ext_cfg.get("coaf_alert_rate", 0.06)
        coaf_boost = ext_cfg.get("coaf_target_boost", 3)

        target_cpfs = set(person_df[person_df["is_target"]]["cpf"])
        acc_cpf = dict(zip(account_df["account_id"], account_df["cpf_cnpj"]))

        # Accounts que geraram transações suspeitas
        suspicious_accs = set()
        if "_is_suspicious" in tx_df.columns:
            suspicious_accs = set(tx_df[tx_df["_is_suspicious"]]["from_account_id"])

        all_accs = list(account_df["account_id"])
        rows = []
        rif_idx = 1

        for acc_id in all_accs:
            cpf_cnpj = acc_cpf.get(acc_id, "")
            is_target = cpf_cnpj in target_cpfs
            is_suspicious = acc_id in suspicious_accs

            prob = coaf_rate * coaf_boost if (is_target or is_suspicious) else coaf_rate
            if random.random() > prob:
                continue

            tipo_alerta = random.choices(
                ["movimentacao_atipica", "fracionamento", "incompatibilidade_renda", "conta_passagem"],
                weights=[30, 25, 25, 20] if is_suspicious else [40, 20, 30, 10],
                k=1,
            )[0]

            periodo_inicio = self.random_date()
            periodo_fim = periodo_inicio + pd.Timedelta(days=random.randint(30, 180))
            if periodo_fim > self.date_end:
                periodo_fim = self.date_end

            rows.append({
                "rif_id": f"RIF-{rif_idx:06d}",
                "cpf_cnpj": cpf_cnpj,
                "account_id": acc_id,
                "tipo_alerta": tipo_alerta,
                "valor_total": round(random.uniform(10_000, 500_000), 2),
                "periodo_inicio": periodo_inicio.strftime("%Y-%m-%d"),
                "periodo_fim": periodo_fim.strftime("%Y-%m-%d"),
                "data_comunicacao": (periodo_fim + pd.Timedelta(days=random.randint(5, 45))).strftime("%Y-%m-%d"),
            })
            rif_idx += 1

        df = pd.DataFrame(rows)
        self.save(df, "suspicious_report")
        return df
