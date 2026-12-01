"""
Referências técnicas reais dos componentes pesquisados.
Fonte: pesquisa de fabricantes (Intel, AMD, Asus, Dell, Lenovo, NVIDIA, etc.)

Este arquivo é a "memória técnica" do projeto — todos os thresholds
usados no benchmark e na classificação vêm daqui.
"""

# PROCESSADOR INTEL — Largura de Banda de Memória (GB/s)

INTEL_THROUGHPUT = {
    14: {"banda_gbs": 89.6, "ram": "DDR5"},
    13: {"banda_gbs": 89.6, "ram": "DDR5"},
    12: {"banda_gbs": 76.8, "ram": "DDR5"},
    11: {"banda_gbs": 51.2, "ram": "DDR4"},
    10: {"banda_gbs": 50.0, "ram": "DDR4"},
    9:  {"banda_gbs": 42.7, "ram": "DDR4"},
    8:  {"banda_gbs": 41.6, "ram": "DDR4"},
    7:  {"banda_gbs": 38.4, "ram": "DDR4"},
    6:  {"banda_gbs": 34.1, "ram": "DDR4"},
    5:  {"banda_gbs": 25.6, "ram": "DDR3"},
    4:  {"banda_gbs": 25.6, "ram": "DDR3"},
    3:  {"banda_gbs": 25.6, "ram": "DDR3"},
    2:  {"banda_gbs": 21.0, "ram": "DDR3"},
    1:  {"banda_gbs": 21.0, "ram": "DDR3"},
}

# PROCESSADOR AMD — Largura de Banda de Memória (GB/s)

AMD_THROUGHPUT = {
    10: {"banda_gbs": 89.6, "arquitetura": "Zen 5",              "serie": "Ryzen 9000", "ram": "DDR5"},
    9:  {"banda_gbs": 83.2, "arquitetura": "Zen 4 APU",          "serie": "Ryzen 8000G","ram": "DDR5"},
    8:  {"banda_gbs": 83.2, "arquitetura": "Zen 4",              "serie": "Ryzen 7000", "ram": "DDR5"},
    7:  {"banda_gbs": 76.8, "arquitetura": "Zen 3+",             "serie": "Ryzen 6000", "ram": "DDR5"},
    6:  {"banda_gbs": 51.2, "arquitetura": "Zen 3",              "serie": "Ryzen 5000", "ram": "DDR4"},
    5:  {"banda_gbs": 51.2, "arquitetura": "Zen 2",              "serie": "Ryzen 4000", "ram": "DDR4"},
    4:  {"banda_gbs": 51.2, "arquitetura": "Zen 2",              "serie": "Ryzen 3000", "ram": "DDR4"},
    3:  {"banda_gbs": 46.9, "arquitetura": "Zen+",               "serie": "Ryzen 2000", "ram": "DDR4"},
    2:  {"banda_gbs": 42.7, "arquitetura": "Zen",                "serie": "Ryzen 1000", "ram": "DDR4"},
    1:  {"banda_gbs": 29.8, "arquitetura": "Bulldozer/Piledriver","serie": "AMD FX",    "ram": "DDR3"},
}

# CLASSIFICAÇÃO DE VIDA TECNOLÓGICA — Throughput (GB/s)
# Válido para Intel e AMD

CLASSIFICACAO_VIDA = [
    {"label": "Atual",                  "min_gbs": 75.0,  "max_gbs": None},
    {"label": "Meia-vida tecnológica",  "min_gbs": 45.0,  "max_gbs": 75.0},
    {"label": "Envelhecendo",           "min_gbs": 30.0,  "max_gbs": 45.0},
    {"label": "Fim de vida tecnológica","min_gbs": 0.0,   "max_gbs": 30.0},
]

def classificar_vida_processador(banda_gbs: float) -> str:
    for c in CLASSIFICACAO_VIDA:
        if c["max_gbs"] is None and banda_gbs >= c["min_gbs"]:
            return c["label"]
        if c["max_gbs"] and c["min_gbs"] <= banda_gbs < c["max_gbs"]:
            return c["label"]
    return "Fim de vida tecnológica"

# BATERIA — Ciclos Estimados (Asus / Dell)

BATERIA_CICLOS = {
    "2010_2021": {"geracoes": "1ª à 11ª Intel", "ciclos_min": 300, "ciclos_max": 500},
    "2022_hoje": {"geracoes": "12ª à 14ª Intel","ciclos_min": 500, "ciclos_max": 1200},
}

# SSD — Classificação por Saúde (%)

SSD_SAUDE = [
    {"label": "Excelente", "min_pct": 90,  "max_pct": 100, "acao": "Operação perfeita. Nenhuma ação."},
    {"label": "Bom",       "min_pct": 51,  "max_pct": 89,  "acao": "Monitorar 1× por mês."},
    {"label": "Atenção",   "min_pct": 11,  "max_pct": 50,  "acao": "Faça backup agora."},
    {"label": "Crítico",   "min_pct": 1,   "max_pct": 10,  "acao": "Risco alto de travamento ou modo somente leitura."},
    {"label": "Fim de vida","min_pct": 0,  "max_pct": 0,   "acao": "Substituir imediatamente."},
]

def classificar_ssd(saude_pct: float) -> dict:
    for s in SSD_SAUDE:
        if s["min_pct"] <= saude_pct <= s["max_pct"]:
            return s
    return SSD_SAUDE[-1]

# PLACA DE VÍDEO INTEGRADA — Faixas de Temperatura (°C)

GPU_INTEGRADA_TEMP = {
    "Intel UHD / Iris Xe": [
        {"status": "IDLE",    "min": 35,  "max": 50,  "situacao": "Repouso normal"},
        {"status": "Ideal",   "min": 60,  "max": 80,  "situacao": "Uso moderado/intenso"},
        {"status": "Alerta",  "min": 85,  "max": 95,  "situacao": "Throttling de clock"},
        {"status": "Crítico", "min": 100, "max": 999, "situacao": "Desligamento automático"},
    ],
    "AMD Radeon Vega/RDNA": [
        {"status": "IDLE",    "min": 40,  "max": 55,  "situacao": "Repouso normal"},
        {"status": "Ideal",   "min": 65,  "max": 85,  "situacao": "Jogos e renderização"},
        {"status": "Crítico", "min": 90,  "max": 95,  "situacao": "Desempenho cortado"},
        {"status": "Falha",   "min": 95,  "max": 999, "situacao": "Falha de hardware"},
    ],
}

# PLACA DE VÍDEO DEDICADA — Faixas de Temperatura (°C)

GPU_DEDICADA_TEMP = {
    "NVIDIA GTX/RTX": [
        {"status": "IDLE",           "min": 30,  "max": 45,  "situacao": "Ventoinhas podem parar (0dB)"},
        {"status": "Ideal",          "min": 65,  "max": 75,  "situacao": "Zona de jogo projetada"},
        {"status": "Alerta",         "min": 80,  "max": 85,  "situacao": "Thermal throttling a partir de 83°C"},
        {"status": "Crítico",        "min": 90,  "max": 999, "situacao": "Risco de danos no chip/VRAM"},
    ],
    "AMD Radeon RX": [
        {"status": "IDLE",           "min": 35,  "max": 50,  "situacao": "Repouso"},
        {"status": "Ideal",          "min": 70,  "max": 80,  "situacao": "Jogos pesados"},
        {"status": "Alerta",         "min": 85,  "max": 95,  "situacao": "Hotspot provavelmente > 100°C"},
        {"status": "Limite Técnico", "min": 100, "max": 110, "situacao": "Reduz vida útil se constante"},
    ],
}

def classificar_temp_gpu(temp: float, fabricante: str, tipo: str = "integrada") -> dict:
    """
    Classifica a temperatura da GPU.
    tipo: 'integrada' ou 'dedicada'
    fabricante: ex. 'Intel UHD / Iris Xe', 'NVIDIA GTX/RTX'
    """
    tabela = GPU_INTEGRADA_TEMP if tipo == "integrada" else GPU_DEDICADA_TEMP
    faixas = tabela.get(fabricante, [])
    for faixa in reversed(faixas):  # reversed: pega o status mais grave primeiro
        if temp >= faixa["min"]:
            return faixa
    return faixas[0] if faixas else {"status": "Desconhecido", "situacao": ""}

# COOLER — RPM de Referência

COOLER_RPM = {
    "C3Tech 120mm": {
        "rpm_normal_min": 1000,
        "rpm_normal_max": 1500,
        "sinal_problema": "Abaixo de 600–800 RPM em carga ou oscilação > 200 RPM",
        "rpm_critico": 800,
    },
    "Cooler Master": {
        "rpm_normal_min": 600,
        "rpm_normal_max": 2000,
        "sinal_problema": "0 RPM ou travado abaixo de 500 RPM com CPU quente",
        "rpm_critico": 500,
    },
}

def avaliar_cooler_rpm(rpm: float, fabricante: str) -> dict:
    ref = COOLER_RPM.get(fabricante)
    if not ref:
        return {"ok": True, "status": "Fabricante não mapeado"}
    if rpm == 0 or rpm < ref["rpm_critico"]:
        return {"ok": False, "status": f"RPM crítico: {rpm}. {ref['sinal_problema']}"}
    if ref["rpm_normal_min"] <= rpm <= ref["rpm_normal_max"]:
        return {"ok": True,  "status": f"RPM normal: {rpm}"}
    return {"ok": True, "status": f"RPM fora da faixa ideal mas operacional: {rpm}"}

# PLACA-MÃE DELL — Tensões de Referência (V)

TENSOES_DELL = {
    "DC_IN":         {"saudavel": 19.5, "problema_abaixo": 10.0,  "consequencia": "Curto na entrada; LED da fonte apaga"},
    "ID_PIN":        {"saudavel":  4.0, "problema_abaixo":  0.1,  "consequencia": "Fonte não reconhecida; bateria não carrega"},
    "STANDBY":       {"saudavel":  3.3, "problema_abaixo":  3.0,  "consequencia": "Notebook sem sinal de vida"},
    "CMOS":          {"saudavel":  3.0, "problema_abaixo":  2.5,  "consequencia": "Loop de boot ou erro de data/hora"},
    "RAM_VCC_DDR4":  {"saudavel":  1.2, "problema_abaixo":  0.1,  "consequencia": "Liga sem imagem (tela preta)"},
}

# PLACA-MÃE LENOVO — Tensões de Referência (V)

TENSOES_LENOVO = {
    "VIN":           {"saudavel": 20.0, "problema_abaixo": 19.0, "consequencia": "Notebook não liga; fonte desarmando"},
    "PROTECAO":      {"saudavel": 20.0, "problema_abaixo":  0.1, "consequencia": "Placa morta por curto em capacitores"},
    "SUPER_IO":      {"saudavel":  3.3, "problema_abaixo":  0.1, "consequencia": "Botão power não funciona"},
    "5V_ALWAYS_ON":  {"saudavel":  5.0, "problema_min": 4.0, "problema_max": 6.0, "consequencia": "USB falha ou componentes queimam"},
    "VCORE_CPU":     {"saudavel":  0.9, "problema_acima": 1.4, "consequencia": "Sobretensão; risco de queima do processador"},
}

def avaliar_tensao(valor: float, ponto: str, fabricante: str) -> dict:
    """
    Avalia se uma tensão medida está dentro do esperado.
    fabricante: 'dell' ou 'lenovo'
    """
    tabela = TENSOES_DELL if fabricante.lower() == "dell" else TENSOES_LENOVO
    ref = tabela.get(ponto)
    if not ref:
        return {"ok": True, "status": "Ponto não mapeado"}

    if "problema_acima" in ref and valor > ref["problema_acima"]:
        return {"ok": False, "status": f"Sobretensão: {valor}V. {ref['consequencia']}"}
    if "problema_abaixo" in ref and valor < ref["problema_abaixo"]:
        return {"ok": False, "status": f"Subtensão: {valor}V. {ref['consequencia']}"}
    return {"ok": True, "status": f"Tensão normal: {valor}V (esperado: {ref['saudavel']}V)"}