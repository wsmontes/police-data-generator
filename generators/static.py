"""
static.py — Dados de referência estática: bairros do RJ, tipos de crime,
operadoras, bancos, nomes de facções e operações.
"""

from __future__ import annotations

# ---------------------------------------------------------------------------
# Territórios — bairros e comunidades reais do Rio de Janeiro
# (nome, tipo, município, zona, lat_centro, lon_centro, pop_estimada, renda_media)
# ---------------------------------------------------------------------------

TERRITORIES = [
    # Zona Norte
    ("Tijuca",              "bairro",      "Rio de Janeiro", "norte",    -22.9253, -43.2330, 163_000, 4500),
    ("Méier",               "bairro",      "Rio de Janeiro", "norte",    -22.9022, -43.2818, 50_000, 3200),
    ("Madureira",           "bairro",      "Rio de Janeiro", "norte",    -22.8728, -43.3380, 51_000, 2100),
    ("Penha",               "bairro",      "Rio de Janeiro", "norte",    -22.8390, -43.2763, 78_000, 1800),
    ("Jacarepaguá",         "bairro",      "Rio de Janeiro", "norte",    -22.9489, -43.3617, 157_000, 2600),
    ("Complexo do Alemão",  "comunidade",  "Rio de Janeiro", "norte",    -22.8579, -43.2580, 70_000, 1100),
    ("Complexo da Maré",    "comunidade",  "Rio de Janeiro", "norte",    -22.8618, -43.2438, 140_000, 1000),
    ("Rocinha",             "comunidade",  "Rio de Janeiro", "norte",    -22.9882, -43.2482, 100_000, 1200),
    ("Cidade de Deus",      "comunidade",  "Rio de Janeiro", "norte",    -22.9487, -43.3588, 40_000, 1050),
    ("Manguinhos",          "comunidade",  "Rio de Janeiro", "norte",    -22.8800, -43.2500, 36_000, 950),
    ("Pavuna",              "bairro",      "Rio de Janeiro", "norte",    -22.8200, -43.3600, 80_000, 1500),
    ("Irajá",               "bairro",      "Rio de Janeiro", "norte",    -22.8286, -43.3316, 97_000, 2000),
    ("Del Castilho",        "bairro",      "Rio de Janeiro", "norte",    -22.8800, -43.2600, 12_000, 2200),
    # Zona Sul
    ("Copacabana",          "bairro",      "Rio de Janeiro", "sul",      -22.9711, -43.1863, 147_000, 7200),
    ("Botafogo",            "bairro",      "Rio de Janeiro", "sul",      -22.9519, -43.1822, 83_000, 6800),
    ("Ipanema",             "bairro",      "Rio de Janeiro", "sul",      -22.9838, -43.1986, 47_000, 9500),
    ("Leblon",              "bairro",      "Rio de Janeiro", "sul",      -22.9838, -43.2238, 47_000, 10_000),
    ("Vidigal",             "comunidade",  "Rio de Janeiro", "sul",      -22.9930, -43.2330, 12_000, 1300),
    # Zona Oeste
    ("Campo Grande",        "bairro",      "Rio de Janeiro", "oeste",    -22.9017, -43.5567, 328_000, 1900),
    ("Santa Cruz",          "bairro",      "Rio de Janeiro", "oeste",    -22.9131, -43.6833, 219_000, 1500),
    ("Bangu",               "bairro",      "Rio de Janeiro", "oeste",    -22.8760, -43.4640, 243_000, 1600),
    ("Realengo",            "bairro",      "Rio de Janeiro", "oeste",    -22.8725, -43.4181, 180_000, 1700),
    ("Barra da Tijuca",     "bairro",      "Rio de Janeiro", "oeste",    -22.9998, -43.3654, 135_000, 8500),
    ("Rio das Pedras",      "comunidade",  "Rio de Janeiro", "oeste",    -22.9850, -43.3600, 63_000, 1100),
    # Centro
    ("Centro",              "bairro",      "Rio de Janeiro", "centro",   -22.9068, -43.1729, 42_000, 5000),
    ("Lapa",                "bairro",      "Rio de Janeiro", "centro",   -22.9123, -43.1811, 5_000, 3500),
    ("São Cristóvão",       "bairro",      "Rio de Janeiro", "centro",   -22.8972, -43.2205, 26_000, 2800),
    # Baixada Fluminense
    ("Duque de Caxias",     "bairro",      "Duque de Caxias",  "baixada", -22.7856, -43.3117, 919_000, 1400),
    ("Nova Iguaçu",         "bairro",      "Nova Iguaçu",     "baixada", -22.7597, -43.4511, 821_000, 1300),
    ("Belford Roxo",        "bairro",      "Belford Roxo",    "baixada", -22.7642, -43.3994, 510_000, 1200),
    ("São João de Meriti",  "bairro",      "São João de Meriti","baixada",-22.8040, -43.3725, 472_000, 1350),
    ("Nilópolis",           "bairro",      "Nilópolis",       "baixada", -22.8058, -43.4232, 158_000, 1600),
    ("Mesquita",            "bairro",      "Mesquita",        "baixada", -22.8020, -43.4190, 176_000, 1350),
    # Niterói / São Gonçalo
    ("Centro - Niterói",    "bairro",      "Niterói",         "niteroi_sao_goncalo", -22.8833, -43.1036, 30_000, 4200),
    ("Icaraí",              "bairro",      "Niterói",         "niteroi_sao_goncalo", -22.8989, -43.0944, 25_000, 6200),
    ("São Gonçalo Centro",  "bairro",      "São Gonçalo",     "niteroi_sao_goncalo", -22.8269, -43.0536, 100_000, 1600),
    ("Alcântara",           "bairro",      "São Gonçalo",     "niteroi_sao_goncalo", -22.8200, -43.0300, 80_000, 1400),
    # Corredores logísticos
    ("Av. Brasil (corredor)",           "corredor_logístico", "Rio de Janeiro", "norte",  -22.8700, -43.3100, 0, 0),
    ("Rodovia Presidente Dutra (trecho RJ)", "corredor_logístico", "Rio de Janeiro", "norte",  -22.7400, -43.3500, 0, 0),
    ("Arco Metropolitano",             "corredor_logístico", "Rio de Janeiro", "baixada", -22.7000, -43.4000, 0, 0),
    ("Rodovia Washington Luiz",         "corredor_logístico", "Rio de Janeiro", "norte",  -22.8100, -43.3000, 0, 0),
    ("BR-101 Sul (trecho RJ)",          "corredor_logístico", "Rio de Janeiro", "oeste",  -22.9500, -43.6000, 0, 0),
    # Áreas de influência
    ("Zona Norte - Influência CV",      "area_influencia", "Rio de Janeiro", "norte",  -22.8600, -43.2700, 0, 0),
    ("Zona Oeste - Influência Milícia", "area_influencia", "Rio de Janeiro", "oeste",  -22.9100, -43.5500, 0, 0),
    ("Baixada - Influência TCP",        "area_influencia", "Duque de Caxias", "baixada", -22.7800, -43.3200, 0, 0),
    ("Niterói - Influência ADA",        "area_influencia", "Niterói", "niteroi_sao_goncalo", -22.8800, -43.1000, 0, 0),
]

# ---------------------------------------------------------------------------
# Tipos de crime — conforme tipificação policial brasileira
# ---------------------------------------------------------------------------

TIPOS_CRIME = [
    "roubo_carga",
    "trafico_drogas",
    "homicidio_doloso",
    "lavagem_dinheiro",
    "porte_ilegal_arma",
    "receptacao",
    "estelionato",
    "extorsao",
    "furto",
    "roubo_veiculo",
    "organizacao_criminosa",
    "corrupcao_ativa",
    "corrupcao_passiva",
    "falsidade_ideologica",
    "sonegacao_fiscal",
    "contrabando",
    "sequestro",
    "lesao_corporal",
]

TIPOS_CRIME_PESOS = [
    15,  # roubo_carga
    20,  # trafico_drogas
    8,   # homicidio_doloso
    5,   # lavagem_dinheiro
    10,  # porte_ilegal_arma
    12,  # receptacao
    8,   # estelionato
    4,   # extorsao
    10,  # furto
    12,  # roubo_veiculo
    3,   # organizacao_criminosa
    2,   # corrupcao_ativa
    2,   # corrupcao_passiva
    3,   # falsidade_ideologica
    4,   # sonegacao_fiscal
    3,   # contrabando
    1,   # sequestro
    6,   # lesao_corporal
]

# ---------------------------------------------------------------------------
# Operadoras de telefonia
# ---------------------------------------------------------------------------

OPERADORAS = ["Vivo", "Claro", "TIM", "Oi"]
OPERADORAS_PESOS = [35, 30, 25, 10]

# ---------------------------------------------------------------------------
# Bancos
# ---------------------------------------------------------------------------

BANCOS = [
    ("001", "Banco do Brasil"),
    ("033", "Santander"),
    ("104", "Caixa Econômica Federal"),
    ("237", "Bradesco"),
    ("341", "Itaú Unibanco"),
    ("260", "Nubank"),
    ("077", "Inter"),
    ("336", "C6 Bank"),
    ("290", "PagBank"),
    ("380", "PicPay"),
    ("403", "Cora"),
    ("323", "Mercado Pago"),
]

BANCOS_PESOS = [15, 12, 15, 14, 16, 10, 6, 4, 3, 2, 1, 2]

# ---------------------------------------------------------------------------
# Facções — nomenclatura simplificada (N1)
# ---------------------------------------------------------------------------

FACCOES = [
    ("CV",     "Comando Vermelho",           "facção"),
    ("TCP",    "Terceiro Comando Puro",       "facção"),
    ("ADA",    "Amigos dos Amigos",           "facção"),
    ("PCC_RJ", "PCC — braço RJ",             "facção"),
]

MILICIAS = [
    ("MIL_OESTE",  "Milícia Zona Oeste",     "milícia"),
    ("MIL_BAIXADA","Milícia Baixada",         "milícia"),
    ("MIL_NITEROI","Milícia Niterói",         "milícia"),
]

# ---------------------------------------------------------------------------
# Nomes de operações policiais (realistas)
# ---------------------------------------------------------------------------

NOMES_OPERACAO = [
    "Torniquete", "Asfixia", "Cerco Fechado", "Maré Limpa", "Escudo",
    "Barreira Total", "Impacto", "Caixa Forte", "Armadilha", "Cativeiro Zero",
    "Laranja Podre", "Blindagem", "Cortina de Ferro", "Pente Fino",
    "Última Milha", "Fronteira Segura", "Guardião", "Sentinela",
    "Raio X", "Pulso Firme", "Lobo Mau", "Cavalo de Troia",
    "Olho Vivo", "Muralha", "Teia de Aranha", "Octopus",
    "Iceberg", "Hydra", "Vulcão", "Rede Fantasma",
]

# ---------------------------------------------------------------------------
# Delegacias / Unidades policiais reais do RJ
# ---------------------------------------------------------------------------

POLICE_UNITS = [
    # Delegacias de Polícia (DP) — Polícia Civil
    ("DP_001", "1ª DP - Centro",              "delegacia",        "Centro"),
    ("DP_005", "5ª DP - Mem de Sá",           "delegacia",        "Lapa"),
    ("DP_006", "6ª DP - Cidade Nova",         "delegacia",        "Centro"),
    ("DP_009", "9ª DP - Catete",              "delegacia",        "Botafogo"),
    ("DP_012", "12ª DP - Copacabana",         "delegacia",        "Copacabana"),
    ("DP_014", "14ª DP - Leblon",             "delegacia",        "Leblon"),
    ("DP_017", "17ª DP - São Cristóvão",      "delegacia",        "São Cristóvão"),
    ("DP_019", "19ª DP - Tijuca",             "delegacia",        "Tijuca"),
    ("DP_021", "21ª DP - Bonsucesso",         "delegacia",        "Penha"),
    ("DP_022", "22ª DP - Penha",              "delegacia",        "Penha"),
    ("DP_027", "27ª DP - Irajá",              "delegacia",        "Irajá"),
    ("DP_029", "29ª DP - Madureira",          "delegacia",        "Madureira"),
    ("DP_032", "32ª DP - Taquara",            "delegacia",        "Jacarepaguá"),
    ("DP_034", "34ª DP - Bangu",              "delegacia",        "Bangu"),
    ("DP_035", "35ª DP - Campo Grande",       "delegacia",        "Campo Grande"),
    ("DP_036", "36ª DP - Santa Cruz",         "delegacia",        "Santa Cruz"),
    ("DP_039", "39ª DP - Pavuna",             "delegacia",        "Pavuna"),
    ("DP_042", "42ª DP - Recreio",            "delegacia",        "Barra da Tijuca"),
    # Batalhões PM
    ("BPM_02", "2º BPM - Botafogo",          "batalhao_pm",      "Botafogo"),
    ("BPM_03", "3º BPM - Méier",             "batalhao_pm",      "Méier"),
    ("BPM_04", "4º BPM - São Cristóvão",     "batalhao_pm",      "São Cristóvão"),
    ("BPM_06", "6º BPM - Tijuca",            "batalhao_pm",      "Tijuca"),
    ("BPM_09", "9º BPM - Rocha Miranda",     "batalhao_pm",      "Irajá"),
    ("BPM_14", "14º BPM - Bangu",            "batalhao_pm",      "Bangu"),
    ("BPM_16", "16º BPM - Olaria",           "batalhao_pm",      "Penha"),
    ("BPM_18", "18º BPM - Jacarepaguá",      "batalhao_pm",      "Jacarepaguá"),
    ("BPM_19", "19º BPM - Copacabana",       "batalhao_pm",      "Copacabana"),
    ("BPM_22", "22º BPM - Maré",             "batalhao_pm",      "Del Castilho"),
    ("BPM_27", "27º BPM - Santa Cruz",       "batalhao_pm",      "Santa Cruz"),
    ("BPM_31", "31º BPM - Recreio",          "batalhao_pm",      "Barra da Tijuca"),
    # Especializadas
    ("DRACO",  "DRACO - Combate ao Crime Organizado",       "dp_especializada", "Centro"),
    ("DRAE",   "DRAE - Combate às Drogas",                  "dp_especializada", "Centro"),
    ("DRCI",   "DRCI - Crimes de Informática",              "dp_especializada", "Centro"),
    ("DHC",    "DHC - Divisão de Homicídios da Capital",    "dp_especializada", "Centro"),
    ("DCOD",   "DCOD - Combate às Drogas (antiga)",         "dp_especializada", "Centro"),
    ("POLINTER","POLINTER - Polícia Interestadual",          "dp_especializada", "Centro"),
    ("DRF",    "DRF - Roubos e Furtos",                     "dp_especializada", "Centro"),
    ("DRCPIM", "DRCPIM - Crimes contra Patrimônio Imaterial","divisao",         "Centro"),
    # Baixada
    ("DP_059", "59ª DP - Duque de Caxias",    "delegacia",        "Duque de Caxias"),
    ("DP_058", "58ª DP - Nova Iguaçu",        "delegacia",        "Nova Iguaçu"),
    ("DP_064", "64ª DP - São João de Meriti",  "delegacia",        "São João de Meriti"),
]

# Mapa bairro → territory (para link rápido)
_TERRITORY_BY_NAME = {t[0]: i for i, t in enumerate(TERRITORIES)}

# ---------------------------------------------------------------------------
# Veículos — marcas e modelos populares no RJ
# ---------------------------------------------------------------------------

VEICULOS = [
    ("Fiat",       "Uno"),
    ("Fiat",       "Argo"),
    ("Fiat",       "Mobi"),
    ("Fiat",       "Strada"),
    ("Fiat",       "Toro"),
    ("Volkswagen", "Gol"),
    ("Volkswagen", "Voyage"),
    ("Volkswagen", "Saveiro"),
    ("Chevrolet",  "Onix"),
    ("Chevrolet",  "S10"),
    ("Chevrolet",  "Tracker"),
    ("Hyundai",    "HB20"),
    ("Hyundai",    "Creta"),
    ("Toyota",     "Hilux"),
    ("Toyota",     "Corolla"),
    ("Renault",    "Kwid"),
    ("Renault",    "Duster"),
    ("Jeep",       "Renegade"),
    ("Honda",      "Civic"),
    ("Honda",      "CG 160"),     # moto
    ("Yamaha",     "Fazer 250"),  # moto
]

CORES_VEICULO = ["Prata", "Preto", "Branco", "Cinza", "Vermelho", "Azul", "Bege"]
CORES_PESOS = [25, 25, 20, 12, 8, 6, 4]

# ---------------------------------------------------------------------------
# Tipos de mercadoria (roubo de carga)
# ---------------------------------------------------------------------------

TIPOS_MERCADORIA = [
    "Eletrônicos",
    "Medicamentos",
    "Alimentos",
    "Combustível",
    "Cigarros",
    "Bebidas",
    "Cosméticos",
    "Pneus",
    "Lubrificantes",
    "Material de construção",
    "Vestuário",
    "Ração animal",
]

# ---------------------------------------------------------------------------
# CNAE para empresas de fachada e legítimas
# ---------------------------------------------------------------------------

CNAES_FACHADA = [
    ("4712-1/00", "Comércio varejista de alimentos em geral"),
    ("4530-7/03", "Comércio varejista de peças e acessórios para veículos"),
    ("4930-2/01", "Transporte rodoviário de carga em geral"),
    ("5611-2/01", "Restaurantes e similares"),
    ("4744-0/05", "Comércio varejista de materiais de construção"),
    ("6201-5/00", "Desenvolvimento de programas de computador sob encomenda"),
    ("4781-4/00", "Comércio varejista de vestuário"),
    ("8011-1/01", "Atividades de vigilância"),
    ("4110-7/00", "Incorporação de empreendimentos imobiliários"),
    ("8121-4/00", "Limpeza em prédios e em domicílios"),
    ("5229-0/02", "Serviços de reboque de veículos"),
    ("9329-8/99", "Exploração de jogos eletrônicos recreativos"),
]

CNAES_LEGITIMAS = [
    ("4711-3/01", "Comércio varejista de mercadorias em geral"),
    ("4721-1/02", "Padaria e confeitaria"),
    ("4771-7/01", "Comércio varejista de produtos farmacêuticos"),
    ("8630-5/04", "Atividades de fisioterapia"),
    ("5510-8/01", "Hotéis"),
    ("4921-3/01", "Transporte rodoviário coletivo de passageiros"),
    ("8711-5/01", "Clínicas e residências geriátricas"),
    ("8599-6/04", "Treinamento em desenvolvimento profissional"),
]

# ---------------------------------------------------------------------------
# Qualificações QSA
# ---------------------------------------------------------------------------

QUALIFICACOES_QSA = [
    "49-Sócio-Administrador",
    "22-Sócio",
    "10-Diretor",
    "05-Administrador",
    "16-Presidente",
    "54-Quotista Minoritário",
]

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def raw_cnae(code: str) -> str:
    """'4711-3/01' → '4711301'"""
    return code.replace("-", "").replace("/", "")
