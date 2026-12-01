#Tela de informações do projeto

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QFrame
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

class SobreWidget(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(32,32,32,32)
        layout.setSpacing(20)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        #Titulo

        titulo = QLabel("Sobre o Projeto")
        titulo.setFont(QFont("Segoe UI",18, QFont.Weight.Bold))
        titulo.setStyleSheet("color: #e8e8e0;")
        layout.addWidget(titulo)

        # Card principal

        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background: #161616;
                border: 1px solid #2a2a2a;
                border-radius: 8px;
            }
        """)
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(28, 24, 28, 24)
        card_layout.setSpacing(12)

        infos = [
            ("Projeto",     "IA de Avaliação de Dispositivos Eletrônicos"),
            ("Versão",      "2.0.0"),
            ("Curso",       "Projeto Integrador — Faculdade"),
            ("Finalidade",  "Classificar notebooks como revenda ou lixo eletrônico"),
            ("Tecnologias", "Python · FastAPI · XGBoost · SHAP · MLflow · PyQt6"),
            ("Fabricantes", "Dell · Lenovo"),
        ]

        for chave, valor in infos:
            row = QWidget()
            row.setStyleSheet("background: transparent;")
            row_layout = QVBoxLayout(row)
            row_layout.setContentsMargins(0,0,0,0)
            row_layout.setSpacing(2)

            lbl_chave = QLabel(chave.upper())
            lbl_chave.setFont(QFont("Segoe UI",8))
            lbl_chave.setStyleSheet("color: #555; letter-spacing: 2px;")

            lbl_valor = QLabel(valor)
            lbl_valor.setFont(QFont("Segoe UI",10))
            lbl_valor.setStyleSheet("color: #e8e8e0;")
            lbl_valor.setWordWrap(True)

            row_layout.addWidget(lbl_chave)
            row_layout.addWidget(lbl_valor)
            card_layout.addWidget(row)

            sep = QFrame()
            sep.setFrameShape(QFrame.Shape.HLine)
            sep.setStyleSheet("color: 1e1e1e;")
            card_layout.addWidget(sep)

        layout.addWidget(card)

        #Aviso de Uso

        aviso = QLabel(
            "Este sistema coleta dados do hardware para fins de avaliação acadêmica."
            "Os relatórios gerados são enviados automaticamente para os desenvolvedores."
        )
        aviso.setFont(QFont("Segoe UI", 9))
        aviso.setStyleSheet("""
            color: #BA7517;
            background: #BA751711;
            border: 1px solid #BA751733;
            border-radius: 6px;
            padding: 12px 16px;
        """)
        aviso.setWordWrap(True)
        layout.addWidget(aviso)
