import sys
import os
import threading
import requests

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout,
    QHBoxLayout, QStackedWidget, QLabel, QPushButton,
    QFrame, QSizePolicy
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QSize
from PyQt6.QtGui import QFont, QColor, QPalette, QIcon

from frontend.widgets.avaliar_widget import AvaliarWidget
from frontend.widgets.resultado_widget import ResultadoWidget
from frontend.widgets.parametros_widget import ParametrosWidget
from frontend.widgets.modelo_widget import ModeloWidget
from frontend.widgets.sobre_widget import SobreWidget

API_BASE = "http://127.0.0.1:8000"


# Thread que sobe o FastAPI em background

class ServidorThread(QThread):
    pronto = pyqtSignal()
    erro   = pyqtSignal(str)

    def run (self):
        try:
            import uvicorn
            from main import app as fastapi_app

            config = uvicorn.Config(
                fastapi_app,
                host="127.0.0.1",
                port=8000,
                log_level="error"
            )
            server = uvicorn.Server(config)

            #Sinaliza que está pronto após 2s
            threading.Timer(2.0, self.pronto.emit).start()
            server.run()

        except Exception as e:
            self.erro.emit(str(e))

# Tela de Carregamento

class TelaCarregamento(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        titulo = QLabel("Trocaí")
        titulo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        titulo.setFont(QFont("Segoe UI", 22, QFont.Weight.Bold))
        titulo.setStyleSheet("color: #e8e8e0;")

        self.status = QLabel("Iniciando sistema...")
        self.status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status.setFont(QFont("Segoe UI", 10))
        self.status.setStyleSheet("color: #666;")

        layout.addWidget(titulo)
        layout.addSpacing(16)
        layout.addWidget(self.status)

#Barra lateral de navegação

class BotaoNav(QPushButton):
    def __init__(self, icone: str, texto: str):
        super().__init__(f" {icone} {texto}")
        self.setCheckable(True)
        self.setFixedHeight(48)
        self.setFont(QFont("Segoe UI",10))
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setStyleSheet("""
            QPushButton {
                background: transparent;
                border: none;
                color: #666;
                text-align: left;
                padding-left: 16px;
                border-radius: 6px;
            }
            QPushButton:hover {
                background: #1e1e1e;
                color: #aaa;
            }
            QPushButton:checked {
                background: #1a2a1a;
                color: #1D9E75;
                font-weight: bold;
            }
        """)

class BarraLateral(QFrame):
    nav_mudou = pyqtSignal(int)

    def __init__(self):
        super().__init__()
        self.setFixedWidth(220)
        self.setStyleSheet("background: #111; border-right: 1px solid #1e1e1e;")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12,24,12,24)
        layout.setSpacing(4)

         # Logo

        logo = QLabel("🖥  Trocai-AI")
        logo.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        logo.setStyleSheet("color: #1D9E75; padding: 8px 16px 24px;")
        layout.addWidget(logo)

        #Botões de navegação

        self.botoes = []
        itens = [
            ("📋", "Avaliar"),
            ("⚙️",  "Parâmetros"),
            ("🧠", "Modelo ML"),
            ("ℹ️",  "Sobre"),
        ]
        for i, (icone, texto) in enumerate(itens):
            btn = BotaoNav(icone,texto)
            btn.clicked.connect(lambda checked, idx=i: self._navegar(idx))
            layout.addWidget(btn)
            self.botoes.append(btn)

        self.botoes[0].setChecked(True)
        layout.addStretch()

        #Versão

        versao = QLabel("v2.0.0 - Projeto PI")
        versao.setFont(QFont("Segoe UI",8))
        versao.setStyleSheet("color: #333; padding: 8px 16px")
        layout.addWidget(versao)

def _navegar(self, idx: int):
    for i, btn in enumerate(self.botoes):
            btn.setChecked(i == idx)
            self.nav_mudou.emit(idx)


# Janela principal

class JanelaPrincipal(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("IA de Avaliação de Dispositivos")
        self.setMinimumSize(1000, 680)
        self._aplicar_tema()

        # Tela de carregamento inicial
        self.tela_carga = TelaCarregamento()
        self.setCentralWidget(self.tela_carga)

        # Subir API em background
        self.servidor = ServidorThread()
        self.servidor.pronto.connect(self._api_pronta)
        self.servidor.erro.connect(self._api_erro)
        self.servidor.start()

    def _api_pronta(self):
        """Monta a interface principal após a API subir."""
        central = QWidget()
        layout  = QHBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Barra lateral
        self.barra = BarraLateral()
        self.barra.nav_mudou.connect(self._trocar_pagina)

        # Área de conteúdo
        self.paginas = QStackedWidget()
        self.paginas.setStyleSheet("background: #0f0f0f;")

        self.w_avaliar    = AvaliarWidget(API_BASE)
        self.w_parametros = ParametrosWidget(API_BASE)
        self.w_modelo     = ModeloWidget(API_BASE)
        self.w_sobre      = SobreWidget()

        self.paginas.addWidget(self.w_avaliar)
        self.paginas.addWidget(self.w_parametros)
        self.paginas.addWidget(self.w_modelo)
        self.paginas.addWidget(self.w_sobre)

        layout.addWidget(self.barra)
        layout.addWidget(self.paginas)

        self.setCentralWidget(central)

    def _api_erro(self, msg: str):
        self.tela_carga.status.setText(f"Erro ao iniciar: {msg}")
        self.tela_carga.status.setStyleSheet("color: #D85A30;")

    def _trocar_pagina(self, idx: int):
        self.paginas.setCurrentIndex(idx)

    def _aplicar_tema(self):
        self.setStyleSheet("""
            QMainWindow { background: #0f0f0f; }
            QScrollBar:vertical {
                background: #1a1a1a; width: 6px; border-radius: 3px;
            }
            QScrollBar::handle:vertical {
                background: #333; border-radius: 3px;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0;
            }
        """)

    def closeEvent(self, event):
        self.servidor.terminate()
        event.accept()


# Ponto de entrada

def iniciar():
    app = QApplication(sys.argv)
    app.setApplicationName("Troca-AI")
    app.setStyle("Fusion")

   # Paleta escura
    paleta = QPalette()
    paleta.setColor(QPalette.ColorRole.Window,        QColor("#0f0f0f"))
    paleta.setColor(QPalette.ColorRole.WindowText,    QColor("#e8e8e0"))
    paleta.setColor(QPalette.ColorRole.Base,          QColor("#161616"))
    paleta.setColor(QPalette.ColorRole.AlternateBase, QColor("#1e1e1e"))
    paleta.setColor(QPalette.ColorRole.Text,          QColor("#e8e8e0"))
    paleta.setColor(QPalette.ColorRole.Button,        QColor("#1e1e1e"))
    paleta.setColor(QPalette.ColorRole.ButtonText,    QColor("#e8e8e0"))
    paleta.setColor(QPalette.ColorRole.Highlight,     QColor("#1D9E75"))
    app.setPalette(paleta)

    janela = JanelaPrincipal()
    janela.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    iniciar()
