import sys
import os
import requests
from datetime import datetime
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.services.report_pdf import gerar_pdf

API = "http://127.0.0.1:8000"


# DETECÇÃO DE HARDWARE

print("=" * 55)
print("  IA DE AVALIAÇÃO DE DISPOSITIVOS ELETRÔNICOS")
print("=" * 55)
print(f"  Data/Hora: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
print("=" * 55)

print("\n📡  DETECTANDO HARDWARE DA MÁQUINA...")
hw = requests.get(f"{API}/detectar").json()

print("\n┌─────────────────────────────────────────────────┐")
print("│              COMPONENTES DETECTADOS             │")
print("├──────────────────────────────┬──────────────────┤")

componentes = [
    ("Processador",         hw.get("processador_nome", "—")),
    ("Geracao",             f"{hw.get('processador_geracao', '—')}a geracao"),
    ("Memoria RAM",         f"{hw.get('ram_gb', '—')} GB"),
    ("Armazenamento",       f"{hw.get('armazenamento_gb', '—')} GB"),
    ("Saude da Bateria",    f"{hw.get('bateria_saude_pct', '—')}%"),
    ("Idade do Aparelho",   f"{hw.get('idade_anos') or 'Nao detectada'}"),
    ("Placa-mae",           "Funcional" if hw.get("placa_mae_ok") == "sim" else "Com defeito"),
    ("Cooler",              "OK" if hw.get("cooler_ok") == "sim" else "Com problema"),
    ("Teclado",             "Funcional" if hw.get("teclado_ok") == "sim" else "Com defeito"),
    ("Sistema Operacional", hw.get("sistema_operacional", "—")),
]

for nome, valor in componentes:
    print(f"|  {nome:<28} |  {str(valor):<16}|")

print("└──────────────────────────────┴──────────────────┘")

if hw.get("avisos"):
    print("\nAVISOS:")
    for aviso in hw["avisos"]:
        print(f"   * {aviso}")

# AVALIAÇÃO

print("\n AVALIANDO DISPOSITIVO...")

r = requests.post(f"{API}/avaliar/auto", json={
    "device_id":      "MINHA-MAQUINA",
    "tela_condicao":  "boa",
    "condicao_geral": "boa"
})

resultado = r.json()

print("\n" + "=" * 55)
if resultado["classificacao"] == "revenda":
    print("  RESULTADO: APTO PARA REVENDA")
else:
    print("  RESULTADO: LIXO ELETRONICO - DESCARTE RECOMENDADO")
print("=" * 55)

print(f"\n  Score de Parametros : {resultado['score_parametros']}/100")
print(f"  Confianca do Modelo : {round(resultado['confianca'] * 100, 1)}%")
print(f"  Prob. Revenda (ML)  : {resultado['prob_ml_revenda']}%")
print(f"\n  {resultado['recomendacao']}")


# SHAP

shap = resultado.get("explicacao_shap", [])
if shap:
    print("\n┌─────────────────────────────────────────────────┐")
    print("│           FATORES QUE INFLUENCIARAM             │")
    print("├──────────────────────────────┬──────────────────┤")
    for item in shap[:8]:
        sinal = "+" if item["contribuicao_shap"] >= 0 else ""
        print(f"|  {item['descricao']:<28} | {sinal}{item['contribuicao_shap']:>8.4f}       |")
    print("└──────────────────────────────┴──────────────────┘")

# GERAR PDF

print("\n Gerando relatorio PDF...")
try:
    caminho_pdf = gerar_pdf(resultado, hw, device_id="MINHA-MAQUINA")
    print(f"  Relatorio salvo em: {caminho_pdf}")
    print(f"\n  Abra o arquivo PDF para visualizar o relatorio completo.")
except Exception as e:
    print(f"  Erro ao gerar PDF: {e}")
    print("  Verifique se o reportlab esta instalado: pip install reportlab")

print("=" * 55)

print("\nDEBUG resultado completo:")
import json
print(json.dumps(resultado, indent=2, ensure_ascii=False))