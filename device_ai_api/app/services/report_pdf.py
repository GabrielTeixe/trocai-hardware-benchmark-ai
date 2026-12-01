from pathlib import Path
from datetime import datetime

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table,
    TableStyle, HRFlowable
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT

#Cores

VERDE =  colors.HexColor("#1D9E75")
VERMELHO = colors.HexColor("#D85A30")
AZUL = colors.HexColor("#185FA5")
CINZA_ESC = colors.HexColor("#2C2C2C")
CINZA_MED = colors.HexColor("#555555")
CINZA_CLAR = colors.HexColor("#f1efe8")
BRANCO = colors.white
PRETO = colors.HexColor("#1a1a1a")

def gerar_pdf(resultado: dict, hardware: dict, device_id: str = "Dispositivo") -> Path:
    pasta = Path("data/relatorios")
    pasta.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    arquivo = pasta /f"relatorio_{device_id}_{timestamp}.pdf"

    doc = SimpleDocTemplate(
        str(arquivo),
        pagesize=A4,
        leftMargin=2*cm, rightMargin=2*cm,
        topMargin =2*cm, bottomMargin=2*cm
    )

    story = []
    estilos = _estilos()
    classificacao = resultado.get("classificacao", "")
    eh_revenda    = classificacao == "revenda"
    cor_status    = VERDE if eh_revenda else VERMELHO
    texto_status  = "APTO PARA REVENDA" if eh_revenda else "LIXO ELETRÔNICO"
    data_hora     = datetime.now().strftime("%d/%m/%Y às %H:%M")

#Cabeçalho

    story.append(Paragraph("IA DE AVALIAÇÃO DE DISPOSITIVOS",estilos["titulo_cinza"]))
    story.append(Spacer(1,6))
    story.append(Paragraph(f"Dispositivo: {device_id}",estilos["subtitulo"]))
    story.append(Paragraph(f"Gerado em: {data_hora}", estilos["meta"]))
    story.append(HRFlowable(width="100%", thickness=1, color=CINZA_MED, spaceAfter=12))

    #Status Principal

    status_data = [[
        Paragraph(texto_status, ParagraphStyle(
            "st", fontSize=18, fontName="Helvetica-Bold",
            textColor=cor_status, alignment=TA_CENTER
        )),
    ]]
    status_table = Table(status_data, colWidths=["100%"])
    status_table.setStyle(TableStyle([
        ("BACKGROUND",(0, 0),(-1, -1), _hex_alpha(cor_status, 0.08)),
        ("BOX", (0,0), (-1,-1),1,cor_status),
        ("TOPPADDING", (0,0), (-1,-1), 14),
        ("BOTTOMPADDING", (0,0),(-1,-1), 14),
        ("ROUNDEDCORNERS", [6]),
    ]))
    story.append(status_table)
    story.append(Spacer(1,8))

    story.append(Paragraph(
        resultado.get("recomendacao",""),
        ParagraphStyle("rec", fontSize=10, textColor=CINZA_MED, alignment=TA_CENTER)
    ))
    story.append(Spacer(1,16))

    #Metricas

    score = resultado.get("score_parametros", 0)
    confianca = round(resultado.get("confianca",0)* 100,1)
    prob_ml = resultado.get("prob_ml_revenda",0)

    metricas_data = [
        [
            Paragraph("SCORE",estilos["card_label"]),
            Paragraph("CONFIANÇA",estilos["card_label"]),
            Paragraph("PROB.ML", estilos["card_label"]),
        ],
        [
            Paragraph(f"{score:.0f}/100",_estilo_val(cor_status)),
            Paragraph(f"{confianca}%", _estilo_val(cor_status)),
            Paragraph(f"{prob_ml}%", _estilo_val(AZUL)),
        ],
    ]
    t = Table(metricas_data, colWidths=["33%","33%","34%"])
    t.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, -1), CINZA_CLAR),
        ("BOX",           (0, 0), (-1, -1), 0.5, CINZA_MED),
        ("INNERGRID",     (0, 0), (-1, -1), 0.5, colors.HexColor("#dddddd")),
        ("TOPPADDING",    (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
        ("ALIGN",         (0, 0), (-1, -1), "CENTER"),
    ]))
    story.append(t)
    story.append(Spacer(1,20))

    #Hardware Detectado

    story.append(Paragraph("HARDWARE DETECTADO", estilos["secao"]))
    story.append(Spacer(1,6))

    mapa_bin = {1: "Funcional",0: "Com defeito","sim": "Funcional", "nao": "Com defeito"}
    mapa_cat = {3: "Ótima", 2: "Boa", 1: "Ruim", 0: "Quebrada/Péssima"}

    hw_rows = [
        ["Componente", "Valor Detectado"],
        ["Processador",        hardware.get("processador_nome", "—")],
        ["Geração",            f"{hardware.get('processador_geracao', '—')}ª geração"],
        ["Memória RAM",        f"{hardware.get('ram_gb', '—')} GB"],
        ["Armazenamento",      f"{hardware.get('armazenamento_gb', '—')} GB"],
        ["Saúde da Bateria",   f"{hardware.get('bateria_saude_pct', '—')}%"],
        ["Idade do Aparelho",  f"{hardware.get('idade_anos') or 'Não detectada'}"],
        ["Placa-mãe",          mapa_bin.get(hardware.get("placa_mae_ok", "—"), "—")],
        ["Cooler",             "OK" if hardware.get("cooler_ok") == "sim" else "Com problema"],
        ["Teclado",            mapa_bin.get(hardware.get("teclado_ok", "—"), "—")],
        ["Sistema Operacional",hardware.get("sistema_operacional", "—")],
    ]

    hw_table = Table(hw_rows, colWidths=[7*cm, 10*cm])
    hw_table.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, 0),  PRETO),
        ("TEXTCOLOR",     (0, 0), (-1, 0),  BRANCO),
        ("FONTNAME",      (0, 0), (-1, 0),  "Helvetica-Bold"),
        ("FONTSIZE",      (0, 0), (-1, 0),  9),
        ("BACKGROUND",    (0, 1), (-1, -1), CINZA_CLAR),
        ("ROWBACKGROUNDS",(0, 1), (-1, -1), [BRANCO, CINZA_CLAR]),
        ("FONTSIZE",      (0, 1), (-1, -1), 9),
        ("GRID",          (0, 0), (-1, -1), 0.5, colors.HexColor("#dddddd")),
        ("TOPPADDING",    (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ("LEFTPADDING",   (0, 0), (-1, -1), 10),
    ]))
    story.append(hw_table)
    story.append(Spacer(1,20))

    #SHAP

    shap = resultado.get("explicacao_shap",[])
    if shap:
        story.append(Paragraph("FATORES DA DECISÃO (SHAP)",estilos["secao"]))
        story.append(Paragraph(
            "Valores positivos favorecem revenda.Negativos favorecem descarte.",
            ParagraphStyle("note",fontSize=8, textColor=CINZA_MED)
        ))
        story.append(Spacer(1,6))

        shap_rows = [["Feature","Contribuição","Impacto"]]
        for item in shap[:8]:
            contrib = item.get("contribuicao_shap",0)
            sinal = "+" if contrib >=0 else ""
            cor_txt = VERDE if contrib >=0 else VERMELHO
            barra = "■" * int(abs(contrib) * 15)
            shap_rows.append([
                item.get("descricao", item.get("feature","")),
                Paragraph(f"{sinal}{contrib:.4f}", ParagraphStyle(
                    "sv", fontSize=9, textColor=cor_txt, fontName="Helvetica-Bold"
                )),
                barra
            ])

        shap_table = Table(shap_rows, colWidths=[7*cm,3*cm,7*cm])
        shap_table.setStyle(TableStyle([
            ("BACKGROUND",    (0, 0), (-1, 0),  PRETO),
            ("TEXTCOLOR",     (0, 0), (-1, 0),  BRANCO),
            ("FONTNAME",      (0, 0), (-1, 0),  "Helvetica-Bold"),
            ("FONTSIZE",      (0, 0), (-1, -1), 9),
            ("ROWBACKGROUNDS",(0, 1), (-1, -1), [BRANCO, CINZA_CLAR]),
            ("GRID",          (0, 0), (-1, -1), 0.5, colors.HexColor("#dddddd")),
            ("TOPPADDING",    (0, 0), (-1, -1), 7),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ("LEFTPADDING",   (0, 0), (-1, -1), 10),
        ]))
        story.append(shap_table)
        story.append(Spacer(1,20))

        #RODAPE

        story.append(HRFlowable(width="100%", thickness=0.5, color=CINZA_MED, spaceBefore=8))
        story.append(Paragraph(
            f"IA de avaliação de Dispositivos | {data_hora}",
            ParagraphStyle("footer", fontSize=8, textColor=CINZA_MED, alignment=TA_CENTER)
        ))

        doc.build(story)
        return arquivo

#HELPERS

def _estilos() -> dict:
    return {
        "titulo_cinza": ParagraphStyle(
            "tg", fontSize=11, fontName="Helvetica-Bold",
            textColor=CINZA_MED, letterSpacing=3
        ),
        "subtitulo": ParagraphStyle(
            "sub", fontSize=18, fontName="Helvetica-Bold", textColor=PRETO
        ),
        "meta": ParagraphStyle(
            "meta", fontSize=9, textColor=CINZA_MED
        ),
        "secao": ParagraphStyle(
            "sec", fontSize=10, fontName="Helvetica-Bold",
            textColor=CINZA_MED, letterSpacing=2,
            borderPad=4, spaceBefore=4
        ),
        "card_label": ParagraphStyle(
            "cl", fontSize=9, textColor=CINZA_MED,
            alignment=TA_CENTER, letterSpacing=1
        ),
    }

def _estilo_val(cor) -> ParagraphStyle:
    return ParagraphStyle(
        "val", fontSize=20, fontName="Helvetica-Bold",
        textColor=cor, alignment=TA_CENTER
    )

def _hex_alpha(cor, alpha: float):
    r = cor.red   + (1 - cor.red)   * (1 - alpha)
    g = cor.green + (1 - cor.green) * (1 - alpha)
    b = cor.blue  + (1 - cor.blue)  * (1 - alpha)
    return colors.Color(r, g, b)
