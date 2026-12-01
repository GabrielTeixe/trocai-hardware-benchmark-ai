from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont


class ResultadoWidget(QWidget):
    def __init__(self, resultado: dict):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 16, 0, 0)
        layout.setSpacing(12)

        classificacao = resultado.get("classificacao", "")
        eh_revenda    = classificacao == "revenda"
        cor           = "#1D9E75" if eh_revenda else "#D85A30"
        icone         = "✅" if eh_revenda else "♻️"
        texto         = "APTO PARA REVENDA" if eh_revenda else "LIXO ELETRÔNICO"
        recomendacao  = resultado.get("recomendacao", "")
        score         = resultado.get("score_parametros", 0)
        confianca     = round(resultado.get("confianca", 0) * 100, 1)
        eliminatorio  = resultado.get("eliminatorio", False)
        motivo        = resultado.get("motivo_eliminatorio")

        # Box de status
        box = QFrame()
        box.setStyleSheet(f"""
            QFrame {{
                background: {cor}11;
                border: 1px solid {cor}44;
                border-radius: 8px;
            }}
        """)
        box_layout = QHBoxLayout(box)
        box_layout.setContentsMargins(20, 16, 20, 16)
        box_layout.setSpacing(16)

        lbl_icone = QLabel(icone)
        lbl_icone.setFont(QFont("Segoe UI", 28))
        lbl_icone.setStyleSheet("border: none; background: transparent;")

        info = QVBoxLayout()
        lbl_class = QLabel(texto)
        lbl_class.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        lbl_class.setStyleSheet(f"color: {cor}; border: none; background: transparent;")

        lbl_rec = QLabel(recomendacao)
        lbl_rec.setFont(QFont("Segoe UI", 9))
        lbl_rec.setStyleSheet("color: #aaa; border: none; background: transparent;")
        lbl_rec.setWordWrap(True)

        info.addWidget(lbl_class)
        info.addWidget(lbl_rec)

        box_layout.addWidget(lbl_icone)
        box_layout.addLayout(info)
        layout.addWidget(box)

        # Motivo eliminatório
        if eliminatorio and motivo:
            lbl_motivo = QLabel(f"⚠  Motivo: {motivo}")
            lbl_motivo.setStyleSheet("color: #D85A30; font-size: 9pt;")
            layout.addWidget(lbl_motivo)

        # Métricas
        frame_met = QFrame()
        frame_met.setStyleSheet("background: transparent;")
        met_layout = QHBoxLayout(frame_met)
        met_layout.setContentsMargins(0, 0, 0, 0)
        met_layout.setSpacing(8)

        for label, valor in [("Score", f"{score:.0f}/100"), ("Confiança", f"{confianca}%")]:
            card = QFrame()
            card.setStyleSheet("""
                QFrame {
                    background: #161616;
                    border: 1px solid #2a2a2a;
                    border-radius: 6px;
                }
            """)
            cl = QVBoxLayout(card)
            cl.setContentsMargins(16, 10, 16, 10)
            lv = QLabel(valor)
            lv.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
            lv.setStyleSheet(f"color: {cor}; border: none;")
            ll = QLabel(label)
            ll.setFont(QFont("Segoe UI", 8))
            ll.setStyleSheet("color: #555; border: none; letter-spacing: 2px;")
            cl.addWidget(lv)
            cl.addWidget(ll)
            met_layout.addWidget(card)

        met_layout.addStretch()
        layout.addWidget(frame_met)

        # SHAP

        shap = resultado.get("explicacao_shap", [])
        if shap:
            lbl_shap = QLabel("Fatores da Decisão")
            lbl_shap.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
            lbl_shap.setStyleSheet("color: #555; letter-spacing: 2px;")
            layout.addWidget(lbl_shap)

            max_abs = max(abs(i.get("contribuicao_shap", 0)) for i in shap) or 1
            for item in shap[:6]:
                contrib = item.get("contribuicao_shap", 0)
                desc    = item.get("descricao", item.get("feature", ""))
                pct     = abs(contrib) / max_abs * 100
                cor_b   = "#1D9E75" if contrib >= 0 else "#D85A30"

                row = QHBoxLayout()
                lbl_d = QLabel(desc)
                lbl_d.setFixedWidth(180)
                lbl_d.setFont(QFont("Segoe UI", 9))
                lbl_d.setStyleSheet("color: #aaa;")

                barra_bg = QFrame()
                barra_bg.setFixedHeight(8)
                barra_bg.setStyleSheet("background: #1e1e1e; border-radius: 4px;")

                barra = QFrame(barra_bg)
                barra.setFixedHeight(8)
                barra.setFixedWidth(max(int(pct * 2), 4))
                barra.setStyleSheet(f"background: {cor_b}; border-radius: 4px;")

                total = sum(abs(i.get("contribuicao_shap", 0)) for i in shap)
                pct_impacto = round(abs(contrib) / total * 100, 1) if total > 0 else 0

                lbl_v = QLabel(f"{pct_impacto}%")
                lbl_v.setFixedWidth(60)
                lbl_v.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
                lbl_v.setStyleSheet(f"color: {cor_b};")
                lbl_v.setAlignment(Qt.AlignmentFlag.AlignRight)

                row.addWidget(lbl_d)
                row.addWidget(barra_bg, 1)
                row.addWidget(lbl_v)
                layout.addLayout(row)
