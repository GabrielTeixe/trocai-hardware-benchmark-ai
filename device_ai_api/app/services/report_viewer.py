"""
app/services/report_viewer.py
Gera relatório HTML visual para apresentações

O relatório é salvo em /data/relatorios/ e pode ser aberto em qualquer navegador.
Inclui todos os dados da avaliação, SHAP values e métricas do modelo.

Uso:
    from app.services.report_viewer import gerar_html
    caminho = gerar_html(resultado, dados_hardware, metricas_modelo)
    # Abre automaticamente no navegador
"""

import json
import os
import webbrowser
from datetime import datetime
from pathlib import Path

from app.core.config import DATA_DIR
from app.core.logging import get_logger

logger = get_logger(__name__)

PASTA_RELATORIOS = DATA_DIR / "relatorios"

def gerar_e_abrir(resultado: dict, dados_hardware: dict,
                  metricas_modelo: dict, device_id: str = "") -> Path:
    caminho = gerar_html(resultado, dados_hardware,metricas_modelo, device_id)
    webbrowser.open(caminho.as_uri())
    logger.info(f"Relatório aberto no navegador: {caminho}")
    return caminho

def gerar_html(resultado: dict, dados_hardware: dict,
               metricas_modelo: dict, device_id: str = "") -> Path:
    PASTA_RELATORIOS.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    nome = f"relatorio_{device_id or 'dispositivo'}_{timestamp}.html"
    caminho = PASTA_RELATORIOS / nome

    html = _renderizar(resultado, dados_hardware, metricas_modelo, device_id)
    caminho.write_text(html, encoding="utf-8")
    logger.info(f"Relatório HTML gerado: {caminho}")
    return caminho


# Renderização

def _renderizar(resultado: dict, hardware: dict,
                modelo: dict, device_id: str) -> str:

    classificacao = resultado.get("classificacao", "")
    e_revenda    = classificacao == "revenda"
    cor_status    = "#1D9E75" if e_revenda else "#D85A30"
    texto_status  = "APTO PARA REVENDA" if e_revenda else "LIXO ELETRÔNICO"
    icone_status  = "✅" if e_revenda else "♻️"

    score = resultado.get("score_paramentros",0)
    confianca = round(resultado.get("confianca",0) * 100,1)
    recomendacao = resultado.get("recomendacao","")
    shap = resultado.get("explicacao_shap", [])

    data_hora = datetime.now().strftime("%d/%m/%Y às %H:%M")

# Nomes legiveis para as features

    labels = {
        "ram_gb":              ("Memória RAM",              "GB"),
        "armazenamento_gb":    ("Armazenamento",            "GB"),
        "bateria_saude_pct":   ("Saúde da Bateria",         "%"),
        "processador_geracao": ("Geração do Processador",   "ª gen"),
        "idade_anos":          ("Idade do Aparelho",        "anos"),
        "tela_condicao":       ("Condição da Tela",         ""),
        "placa_mae_ok":        ("Placa-mãe",                ""),
        "cooler_ok":           ("Resfriamento",             ""),
        "teclado_ok":          ("Teclado",                  ""),
        "condicao_geral":      ("Condição Geral",           ""),
    }
    mapa_inverso = {3: "Ótima", 2: "Boa", 1: "Ruim", 0: "Quebrada/Péssima", 1: "Sim/Ruim"}
    mapa_bin     = {1: "Funcional", 0: "Com defeito"}

    def formatar_valor(chave,valor):
        if chave in ("placa_mae_ok", "cooler_ok","teclado_ok"):
            return mapa_bin.get(int(valor), str(valor))
        if chave in ("tela_condicao", "condicao_geral"):
            return {3: "Ótima", 2: "Boa", 1: "Ruim", 0: "Quebrada/Péssima"}.get(int(valor), str (valor))

        return valor

#Cards do Hardware

    cards_hw = ""
    for chave, (label, unidade) in labels.items():
        valor_bruto = hardware.get(chave, "-")
        valor_fmt = formatar_valor(chave, valor_bruto)
        cards_hw += f"""
        <div class="hw-card">
            <span class="hw-label">{label}</span>
            <span class="hw-valor">{valor_fmt}<small> {unidade}</small></span>
        </div>"""

#Barras shap

    barras_shap = ""
    if shap:
        max_abs = max(abs(item.get("contribuicao_shap", 0)) for item in shap) or 1
        for item in shap[:8]:
            contrib = item.get("contribuicao_shap", 0)
            desc    = item.get("descricao", item.get("feature", ""))
            pct     = abs(contrib) / max_abs * 100
            cor     = "#1D9E75" if contrib >= 0 else "#D85A30"
            sinal   = "+" if contrib >= 0 else ""
            barras_shap += f"""
            <div class="shap-row">
                <span class="shap-label">{desc}</span>
                <div class="shap-barra-bg">
                    <div class="shap-barra" style="width:{pct:.1f}%;background:{cor}"></div>
                </div>
                <span class="shap-val" style="color:{cor}">{sinal}{contrib:.3f}</span>
            </div>"""
    else:
        barras_shap = "<p style='color:#888;font-size:13px'>SHAP não disponível para esta avaliação.</p>"

# Métricas do modelo
    acc_treino = round(modelo.get("acuracia_treino", 0) * 100, 1)
    acc_teste  = round(modelo.get("acuracia_teste",  0) * 100, 1)
    run_id     = modelo.get("mlflow_run_id", "—")

    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Relatório de Avaliação — {device_id or 'Dispositivo'}</title>
<style>
  @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans:wght@300;400;600&display=swap');

  *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}

  body {{
    font-family: 'IBM Plex Sans', sans-serif;
    background: #0f0f0f;
    color: #e8e8e0;
    min-height: 100vh;
    padding: 40px 24px;
  }}

  .container {{ max-width: 860px; margin: 0 auto; }}

  /* ── Cabeçalho ── */
  header {{
    border-bottom: 1px solid #2a2a2a;
    padding-bottom: 24px;
    margin-bottom: 36px;
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
  }}
  .titulo {{ font-size: 11px; letter-spacing: 3px; color: #555; text-transform: uppercase; margin-bottom: 8px; }}
  h1 {{ font-size: 22px; font-weight: 600; color: #e8e8e0; }}
  .meta {{ font-size: 12px; color: #555; font-family: 'IBM Plex Mono', monospace; text-align: right; line-height: 1.8; }}

  /* ── Status principal ── */
  .status-box {{
    border: 1px solid {cor_status}44;
    background: {cor_status}0d;
    border-radius: 4px;
    padding: 28px 32px;
    margin-bottom: 32px;
    display: flex;
    align-items: center;
    gap: 24px;
  }}
  .status-icone {{ font-size: 40px; }}
  .status-texto h2 {{ font-size: 24px; font-weight: 600; color: {cor_status}; letter-spacing: 1px; }}
  .status-texto p {{ font-size: 14px; color: #aaa; margin-top: 6px; line-height: 1.5; }}

  /* ── Score e confiança ── */
  .metricas-grid {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 12px;
    margin-bottom: 32px;
  }}
  .metrica-card {{
    background: #161616;
    border: 1px solid #2a2a2a;
    border-radius: 4px;
    padding: 18px 20px;
    text-align: center;
  }}
  .metrica-card .val {{
    font-size: 28px;
    font-weight: 600;
    font-family: 'IBM Plex Mono', monospace;
    color: {cor_status};
  }}
  .metrica-card .lbl {{
    font-size: 11px;
    color: #555;
    letter-spacing: 2px;
    text-transform: uppercase;
    margin-top: 4px;
  }}

  /* ── Seções ── */
  .secao {{ margin-bottom: 32px; }}
  .secao-titulo {{
    font-size: 11px;
    letter-spacing: 3px;
    color: #555;
    text-transform: uppercase;
    margin-bottom: 16px;
    padding-bottom: 8px;
    border-bottom: 1px solid #1e1e1e;
  }}

  /* ── Hardware grid ── */
  .hw-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
    gap: 8px;
  }}
  .hw-card {{
    background: #161616;
    border: 1px solid #2a2a2a;
    border-radius: 4px;
    padding: 12px 16px;
    display: flex;
    flex-direction: column;
    gap: 4px;
  }}
  .hw-label {{ font-size: 11px; color: #555; letter-spacing: 1px; }}
  .hw-valor {{ font-size: 16px; font-weight: 600; font-family: 'IBM Plex Mono', monospace; color: #e8e8e0; }}
  .hw-valor small {{ font-size: 11px; font-weight: 400; color: #666; }}

  /* ── SHAP ── */
  .shap-row {{ display: flex; align-items: center; gap: 12px; margin-bottom: 10px; }}
  .shap-label {{ font-size: 13px; color: #aaa; min-width: 180px; flex-shrink: 0; }}
  .shap-barra-bg {{ flex: 1; background: #1e1e1e; border-radius: 2px; height: 8px; overflow: hidden; }}
  .shap-barra {{ height: 100%; border-radius: 2px; transition: width 0.3s; }}
  .shap-val {{ font-family: 'IBM Plex Mono', monospace; font-size: 12px; min-width: 60px; text-align: right; }}

  /* ── Modelo ── */
  .modelo-grid {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 8px;
  }}
  .modelo-item {{
    background: #161616;
    border: 1px solid #2a2a2a;
    border-radius: 4px;
    padding: 12px 16px;
  }}
  .modelo-item .k {{ font-size: 11px; color: #555; letter-spacing: 1px; margin-bottom: 4px; }}
  .modelo-item .v {{ font-size: 15px; font-family: 'IBM Plex Mono', monospace; color: #e8e8e0; }}

  /* ── Rodapé ── */
  footer {{
    margin-top: 48px;
    padding-top: 20px;
    border-top: 1px solid #1e1e1e;
    font-size: 11px;
    color: #3a3a3a;
    display: flex;
    justify-content: space-between;
    font-family: 'IBM Plex Mono', monospace;
  }}

  @media print {{
    body {{ background: white; color: #111; padding: 20px; }}
    .status-box {{ border-color: #ccc; background: #f9f9f9; }}
    .hw-card, .metrica-card, .modelo-item {{ background: #f5f5f5; border-color: #ddd; }}
  }}
</style>
</head>
<body>
<div class="container">

  <header>
    <div>
      <p class="titulo">Relatório de Avaliação de Dispositivo</p>
      <h1>{device_id or "Dispositivo sem ID"}</h1>
    </div>
    <div class="meta">
      <div>{data_hora}</div>
      <div>IA Classificação v2.0</div>
    </div>
  </header>

  <!-- Status -->
  <div class="status-box">
    <span class="status-icone">{icone_status}</span>
    <div class="status-texto">
      <h2>{texto_status}</h2>
      <p>{recomendacao}</p>
    </div>
  </div>

  <!-- Métricas -->
  <div class="metricas-grid">
    <div class="metrica-card">
      <div class="val">{score:.0f}<small style="font-size:14px">/100</small></div>
      <div class="lbl">Score</div>
    </div>
    <div class="metrica-card">
      <div class="val">{confianca}<small style="font-size:14px">%</small></div>
      <div class="lbl">Confiança</div>
    </div>
    <div class="metrica-card">
      <div class="val" style="font-size:18px;color:#888">
        {"ELIMINATÓRIO" if resultado.get("eliminatorio") else "MODELO ML"}
      </div>
      <div class="lbl">Método</div>
    </div>
  </div>

  <!-- Hardware -->
  <div class="secao">
    <p class="secao-titulo">Dados do Hardware</p>
    <div class="hw-grid">{cards_hw}</div>
  </div>

  <!-- SHAP -->
  <div class="secao">
    <p class="secao-titulo">Explicabilidade — Fatores da Decisão</p>
    <p style="font-size:12px;color:#555;margin-bottom:16px">
      Valores positivos contribuíram para revenda. Negativos para descarte.
    </p>
    {barras_shap}
  </div>

  <!-- Modelo -->
  <div class="secao">
    <p class="secao-titulo">Métricas do Modelo</p>
    <div class="modelo-grid">
      <div class="modelo-item"><div class="k">Acurácia Treino</div><div class="v">{acc_treino}%</div></div>
      <div class="modelo-item"><div class="k">Acurácia Teste</div><div class="v">{acc_teste}%</div></div>
      <div class="modelo-item"><div class="k">MLflow Run ID</div><div class="v" style="font-size:11px;word-break:break-all">{run_id[:20] if run_id != '—' else '—'}</div></div>
    </div>
  </div>

  <footer>
    <span>IA de Avaliação de Dispositivos — Projeto Acadêmico</span>
    <span>Gerado em {data_hora}</span>
  </footer>

</div>
</body>
</html>"""