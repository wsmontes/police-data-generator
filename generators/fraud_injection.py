"""
fraud_injection.py — Pós-processamento: injeta padrões de crime/fraude
que cruzam múltiplas tabelas já geradas.

Padrões implementados:
- corrupt_officer:  operações falham quando officer específico participa
- sim_swap_identity: IMEI de líder reutilizado com chip de laranja
- territorial_pressure: timeline de ROs + controle territorial → expansão
- recidivist_network: marca reincidentes ligados à mesma organização
"""

from __future__ import annotations

import random

import pandas as pd

from generators.base import BaseGenerator


class FraudInjector(BaseGenerator):
    """Executa APÓS todos os geradores — enriquece dados já criados."""

    def generate(self) -> pd.DataFrame:
        self._inject_corrupt_officer()
        self._inject_sim_swap()
        self._inject_recidivist_flag()
        # Retorna df vazio — artefatos são side-effects nas tabelas existentes
        return pd.DataFrame()

    # ------------------------------------------------------------------
    # 1. corrupt_officer — operações com resultado "negativo" correlacionadas
    #    a um mesmo policial (vazamento de informação)
    # ------------------------------------------------------------------
    def _inject_corrupt_officer(self) -> None:
        operation_df = self.ctx.get("operation")
        person_df = self.ctx.get("person")
        fraud_cfg = self.config.get("fraud_patterns", {})
        pct = fraud_cfg.get("corrupt_officer_pct", 0.03)

        if operation_df is None or person_df is None:
            return

        normals = person_df[~person_df["is_target"] & ~person_df["is_laranja"]]
        if normals.empty:
            return

        # Eleger 1–2 "moles"
        n_corrupt = max(1, int(len(normals) * pct * 0.01))
        corrupt_cpfs = list(normals.sample(min(n_corrupt, len(normals)), random_state=self.seed)["cpf"])

        # Marcar operações que falharam e vincular ao policial corrupto
        neg_ops = operation_df[operation_df["resultado_resumo"].str.contains("negativo", case=False, na=False)]
        if neg_ops.empty:
            return

        rows = []
        for _, op in neg_ops.iterrows():
            cpf = random.choice(corrupt_cpfs)
            rows.append({
                "operation_id": op["operation_id"],
                "cpf_policial_corrupto": cpf,
                "tipo_vinculo": "informante_interno",
                "observacao": "Resultado negativo correlacionado com presença do agente",
            })

        df = pd.DataFrame(rows)
        self.save(df, "corrupt_officer_link")
        self.ctx["corrupt_officer_link"] = df

    # ------------------------------------------------------------------
    # 2. sim_swap_identity — mesmo IMEI usado com múltiplos chips ao longo
    #    do tempo (líder troca chip para fugir de interceptação)
    # ------------------------------------------------------------------
    def _inject_sim_swap(self) -> None:
        device_df = self.ctx.get("device")
        phone_df = self.ctx.get("phone_line")
        person_df = self.ctx.get("person")
        fraud_cfg = self.config.get("fraud_patterns", {})
        pct = fraud_cfg.get("sim_swap_pct", 0.08)

        if device_df is None or phone_df is None or person_df is None:
            return

        targets = person_df[person_df["is_target"]]
        if targets.empty:
            return

        target_cpfs = set(targets["cpf"])
        target_devices = device_df[device_df["cpf_portador"].isin(target_cpfs)]
        if target_devices.empty:
            return

        # Select devices to swap
        n_swap = max(1, int(len(target_devices) * pct))
        swap_devices = target_devices.sample(min(n_swap, len(target_devices)), random_state=self.seed)

        laranjas = person_df[person_df["is_laranja"]]
        laranja_cpfs = list(laranjas["cpf"]) if not laranjas.empty else list(targets["cpf"])

        rows = []
        swap_idx = 1
        for _, dev in swap_devices.iterrows():
            # Gerar 2-4 trocas de chip
            n_swaps = random.randint(2, 4)
            for j in range(n_swaps):
                cpf_chip = random.choice(laranja_cpfs)
                dt = self.random_date()
                rows.append({
                    "swap_id": f"SWAP-{swap_idx:06d}",
                    "device_id": dev["device_id"],
                    "imei": dev["imei"],
                    "cpf_dispositivo_original": dev["cpf_portador"],
                    "cpf_chip_atual": cpf_chip,
                    "data_troca": dt.strftime("%Y-%m-%d"),
                    "sequencia": j + 1,
                })
                swap_idx += 1

        df = pd.DataFrame(rows)
        self.save(df, "sim_swap_event")
        self.ctx["sim_swap_event"] = df

    # ------------------------------------------------------------------
    # 3. recidivist_network — marca CPFs que reaparecem em múltiplos
    #    arrestos ligados à mesma organização
    # ------------------------------------------------------------------
    def _inject_recidivist_flag(self) -> None:
        arrest_df = self.ctx.get("arrest")
        org_member_df = self.ctx.get("organization_member")

        if arrest_df is None or org_member_df is None:
            return

        # Contar arrestos por CPF
        arrest_counts = arrest_df.groupby("cpf").size().reset_index(name="n_arrestos")
        recidivists = arrest_counts[arrest_counts["n_arrestos"] >= 2]

        if recidivists.empty:
            return

        # Vincular a organização
        member_map = org_member_df.groupby("cpf")["org_id"].apply(list).to_dict()

        rows = []
        for _, r in recidivists.iterrows():
            cpf = r["cpf"]
            orgs = member_map.get(cpf, [])
            rows.append({
                "cpf": cpf,
                "n_arrestos": r["n_arrestos"],
                "organizacoes_vinculadas": ";".join(orgs) if orgs else "",
                "is_recidivist": True,
            })

        df = pd.DataFrame(rows)
        self.save(df, "recidivist_flag")
        self.ctx["recidivist_flag"] = df
