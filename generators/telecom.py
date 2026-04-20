"""
telecom.py — Geradores de: phone_line, device, call_record, device_seizure.

Padrões de fraude:
- sim_swap: mesmo IMEI com múltiplos chips ao longo do tempo
- Alvos têm mais pré-pagos
- CDR volumoso: pré-pagos ~30/dia, pós ~60/dia (N3)
"""

from __future__ import annotations

import random
import hashlib

import pandas as pd

from generators.base import BaseGenerator
from generators.static import OPERADORAS, OPERADORAS_PESOS


def _gen_imei() -> str:
    """Gera IMEI de 15 dígitos (formato realista)."""
    tac = f"{random.randint(10000000, 99999999)}"
    serial = f"{random.randint(100000, 999999)}"
    base = tac + serial
    # Luhn check digit
    digits = [int(d) for d in base]
    total = 0
    for i, d in enumerate(reversed(digits)):
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    check = (10 - (total % 10)) % 10
    return base + str(check)


def _gen_phone() -> str:
    ddd = random.choice(["21", "22", "24"])
    prefixo = random.choice(["9"])
    numero = f"{random.randint(10000000, 99999999)}"
    return f"({ddd}) {prefixo}{numero[:4]}-{numero[4:]}"


class PhoneLineGenerator(BaseGenerator):
    def generate(self) -> pd.DataFrame:
        n = self.config["volumes"]["phone_lines"]
        person_df = self.ctx["person"]
        fraud_cfg = self.config["fraud_patterns"]
        sim_swap_pct = fraud_cfg.get("sim_swap_pct", 0.08)

        targets = person_df[person_df["is_target"]]
        all_cpfs = list(person_df["cpf"])
        target_cpfs = set(targets["cpf"])

        rows = []
        numbers_seen = set()
        for i in range(1, n + 1):
            numero = _gen_phone()
            while numero in numbers_seen:
                numero = _gen_phone()
            numbers_seen.add(numero)

            # Alvos têm mais linhas
            if random.random() < 0.3 and target_cpfs:
                cpf = random.choice(list(target_cpfs))
                is_prepaid = random.random() < 0.70  # alvos preferem pré-pago
            else:
                cpf = random.choice(all_cpfs)
                is_prepaid = random.random() < 0.40

            operadora = random.choices(OPERADORAS, weights=OPERADORAS_PESOS, k=1)[0]

            rows.append({
                "phone_id": f"PH-{i:06d}",
                "numero": numero,
                "cpf_titular": cpf,
                "operadora": operadora,
                "data_ativacao": self.random_date(
                    start=pd.Timestamp("2019-01-01"),
                    end=self.date_end,
                ).strftime("%Y-%m-%d"),
                "status": random.choices(
                    ["ativa", "cancelada", "interceptada"],
                    weights=[80, 15, 5], k=1
                )[0],
                "is_prepaid": is_prepaid,
            })

        df = pd.DataFrame(rows)
        self.save(df, "phone_line")
        return df


class DeviceGenerator(BaseGenerator):
    def generate(self) -> pd.DataFrame:
        n = self.config["volumes"]["devices"]
        person_df = self.ctx["person"]
        phone_df = self.ctx["phone_line"]
        sim_swap_pct = self.config["fraud_patterns"].get("sim_swap_pct", 0.08)

        targets = person_df[person_df["is_target"]]
        target_cpfs = set(targets["cpf"])
        all_cpfs = list(person_df["cpf"])

        rows = []
        imeis_seen = set()
        for i in range(1, n + 1):
            imei = _gen_imei()
            while imei in imeis_seen:
                imei = _gen_imei()
            imeis_seen.add(imei)

            if random.random() < 0.3 and target_cpfs:
                cpf = random.choice(list(target_cpfs))
            else:
                cpf = random.choice(all_cpfs)

            marca = random.choices(
                ["Samsung", "Motorola", "Xiaomi", "Apple", "LG", "Positivo"],
                weights=[30, 25, 20, 10, 8, 7], k=1
            )[0]
            modelos = {
                "Samsung": ["Galaxy A14", "Galaxy A54", "Galaxy S23", "Galaxy M13"],
                "Motorola": ["Moto G73", "Moto E22", "Moto G53", "Edge 40"],
                "Xiaomi": ["Redmi Note 12", "Poco X5", "Redmi 12C"],
                "Apple": ["iPhone 11", "iPhone 13", "iPhone SE"],
                "LG": ["K62", "K52"],
                "Positivo": ["Twist 4", "Twist Mini"],
            }

            rows.append({
                "device_id": f"DEV-{i:06d}",
                "imei": imei,
                "marca": marca,
                "modelo": random.choice(modelos[marca]),
                "cpf_portador": cpf,
            })

        df = pd.DataFrame(rows)
        self.save(df, "device")
        return df


class CallRecordGenerator(BaseGenerator):
    def generate(self) -> pd.DataFrame:
        phone_df = self.ctx["phone_line"]
        erb_df = self.ctx["cell_tower"]
        person_df = self.ctx["person"]

        active_phones = phone_df[phone_df["status"] != "cancelada"]
        phone_ids = list(active_phones["phone_id"])
        phone_numbers = dict(zip(active_phones["phone_id"], active_phones["numero"]))
        phone_prepaid = dict(zip(active_phones["phone_id"], active_phones["is_prepaid"]))
        phone_cpf = dict(zip(active_phones["phone_id"], active_phones["cpf_titular"]))

        target_cpfs = set(person_df[person_df["is_target"]]["cpf"])
        erb_ids = list(erb_df["erb_id"])

        months = self.monthly_dates()

        rows = []
        cdr_idx = 1

        for month in months:
            for phone_id in phone_ids:
                is_prepaid = phone_prepaid.get(phone_id, True)
                cpf = phone_cpf.get(phone_id, "")
                is_target = cpf in target_cpfs

                # N3: volume de CDR proporcional
                if is_prepaid:
                    daily_avg = 1.0 if not is_target else 1.5
                else:
                    daily_avg = 2.0 if not is_target else 3.0

                n_calls = max(1, int(daily_avg * 30 * random.uniform(0.5, 1.5)))

                # Limitar para não explodir: sample a fraction
                n_calls = min(n_calls, 5)

                for _ in range(n_calls):
                    dest_phone = random.choice(phone_ids)
                    while dest_phone == phone_id:
                        dest_phone = random.choice(phone_ids)

                    dt = month + pd.Timedelta(
                        days=random.randint(0, 27),
                        hours=random.randint(6, 23),
                        minutes=random.randint(0, 59),
                    )

                    tipo = random.choices(
                        ["voz", "sms", "dados"],
                        weights=[50, 30, 20], k=1
                    )[0]

                    duration = 0
                    if tipo == "voz":
                        duration = random.randint(5, 600)
                    elif tipo == "sms":
                        duration = 0

                    rows.append({
                        "cdr_id": f"CDR-{cdr_idx:09d}",
                        "from_phone_id": phone_id,
                        "from_number": phone_numbers.get(phone_id, ""),
                        "to_phone_id": dest_phone,
                        "to_number": phone_numbers.get(dest_phone, ""),
                        "datetime_start": dt.strftime("%Y-%m-%d %H:%M:%S"),
                        "duration_seconds": duration,
                        "tipo": tipo,
                        "erb_id_origin": random.choice(erb_ids),
                        "erb_id_dest": random.choice(erb_ids),
                    })
                    cdr_idx += 1

        df = pd.DataFrame(rows)
        self.save(df, "call_record")
        return df


class DeviceSeizureGenerator(BaseGenerator):
    def generate(self) -> pd.DataFrame:
        # Will be populated after events.py generates operations
        # For now, generates empty — fraud_injection fills it
        df = pd.DataFrame(columns=[
            "seizure_id", "device_id", "operation_id",
            "data_apreensao", "local", "conteudo_extraido",
        ])
        return df
