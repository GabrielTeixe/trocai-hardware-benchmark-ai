#Detecta o hardware automaticamente e pede apenas a inspeção física.

import requests
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QComboBox, QFrame, QScrollArea,
    QLineEdit, QGridLayout
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QFont

from frontend.widgets.resultado_widget import ResultadoWidget

# Threads

class DeteccaoThread(QThread):
    concluido = pyqtSignal(dict)
    erro = pyqtSignal(str)

    def __init__(self, api_base):
        super().__init__()
        self.api_base = api_base

    def run(self):
        try:
            r = requests.get(f"{self.api_base}/detectar", timeout=30)
            self.concluido.emit(r.json())
        except Exception as e:
            self.erro.emit(str(e))


class AvaliacaoThread(QThread):
    concluido = pyqtSignal(dict)
    erro = pyqtSignal(str)

    def __init__(self, api_base, payload):
        super().__init__()
        self.api_base = api_base
        self.payload  = payload

    def run(self):
        try:
            r = requests.post(
                f"{self.api_base}/avaliar/auto",
                json=self.payload,
                timeout=60
            )
            if r.status_code == 200:
                self.concluido.emit(r.json())
            else:
                self.erro.emit(r.json().get("detail", "Erro desconhecido"))
        except Exception as e:
            self.erro.emit(str(e))


# Card de hardware detectado

class HardwareCard(QFrame):
    def __init__(self, label: str, valor: str, ok: bool = True):
        super().__init__()
        self.setStyleSheet(f"""
            QFrame {{
                background: #161616;
                border: 1px solid {'#1D9E7544' if ok else '#D85A3044'};
                border-radius: 6px;
            }}
        """)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(2)

        lbl = QLabel(label)
        lbl.setFont(QFont("Segoe UI", 8))
        lbl.setStyleSheet("color: #555; border: none;")

        val = QLabel(str(valor))
        val.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        val.setStyleSheet(f"color: {'#e8e8e0' if ok else '#D85A30'}; border: none;")

        layout.addWidget(lbl)
        layout.addWidget(val)


#  Widget principal

class AvaliarWidget(QWidget):
    def __init__(self, api_base: str):
        super().__init__()
        self.api_base = api_base
        self.hardware = {}

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        conteudo = QWidget()
        self.lp  = QVBoxLayout(conteudo)
        self.lp.setContentsMargins(32, 32, 32, 32)
        self.lp.setSpacing(20)

        scroll.setWidget(conteudo)

        ext = QVBoxLayout(self)
        ext.setContentsMargins(0, 0, 0, 0)
        ext.addWidget(scroll)

        self._construir()

    def _construir(self):
        # Título
        titulo = QLabel("Avaliar Dispositivo")
        titulo.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        titulo.setStyleSheet("color: #e8e8e0;")
        self.lp.addWidget(titulo)

        sub = QLabel("O hardware é detectado automaticamente. Informe apenas a inspeção física.")
        sub.setFont(QFont("Segoe UI", 10))
        sub.setStyleSheet("color: #555;")
        self.lp.addWidget(sub)

        # ID do dispositivo
        frame_id = QFrame()
        frame_id.setStyleSheet("background: #161616; border: 1px solid #2a2a2a; border-radius: 6px;")
        lid = QHBoxLayout(frame_id)
        lid.setContentsMargins(16, 12, 16, 12)

        lbl_id = QLabel("ID do Dispositivo:")
        lbl_id.setFont(QFont("Segoe UI", 10))
        lbl_id.setStyleSheet("color: #aaa; border: none;")

        self.campo_id = QLineEdit()
        self.campo_id.setPlaceholderText("Ex: NB-001, DELL-LAB-03...")
        self.campo_id.setStyleSheet("""
            QLineEdit {
                background: #0f0f0f; border: 1px solid #2a2a2a;
                border-radius: 4px; color: #e8e8e0;
                padding: 6px 10px; font-size: 10pt;
            }
        """)
        lid.addWidget(lbl_id)
        lid.addWidget(self.campo_id)
        self.lp.addWidget(frame_id)

        # Hardware detectado
        lbl_hw = QLabel("Hardware Detectado Automaticamente")
        lbl_hw.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        lbl_hw.setStyleSheet("color: #555; letter-spacing: 1px;")
        self.lp.addWidget(lbl_hw)

        self.grid_hardware = QGridLayout()
        self.grid_hardware.setSpacing(8)
        self.lp.addLayout(self.grid_hardware)

        self.label_status = QLabel("Clique em 'Detectar Hardware' para iniciar...")
        self.label_status.setStyleSheet("color: #444; font-size: 10pt;")
        self.lp.addWidget(self.label_status)

        # Botão detectar
        self.btn_detectar = QPushButton("🔍  Detectar Hardware")
        self.btn_detectar.setFixedHeight(42)
        self.btn_detectar.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        self.btn_detectar.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_detectar.setStyleSheet("""
            QPushButton {
                background: #185FA5; color: white;
                border: none; border-radius: 6px; padding: 0 20px;
            }
            QPushButton:hover { background: #1a6fc4; }
            QPushButton:disabled { background: #1e1e1e; color: #444; }
        """)
        self.btn_detectar.clicked.connect(self._detectar)
        self.lp.addWidget(self.btn_detectar)

        # Separador
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("color: #1e1e1e;")
        self.lp.addWidget(sep)

        # Inspeção física
        lbl_insp = QLabel("Inspeção Física  —  preencha após avaliar visualmente")
        lbl_insp.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        lbl_insp.setStyleSheet("color: #555;")
        self.lp.addWidget(lbl_insp)

        grid_insp = QGridLayout()
        grid_insp.setSpacing(12)

        grid_insp.addWidget(self._lbl("Condição da Tela"), 0, 0)
        self.combo_tela = self._combo(["otima", "boa", "ruim", "quebrada"])
        grid_insp.addWidget(self.combo_tela, 0, 1)

        grid_insp.addWidget(self._lbl("Condição Geral do Chassi"), 1, 0)
        self.combo_geral = self._combo(["otima", "boa", "ruim", "pessima"])
        grid_insp.addWidget(self.combo_geral, 1, 1)

        self.lp.addLayout(grid_insp)

        # Botão avaliar
        self.btn_avaliar = QPushButton("✅  Avaliar Dispositivo")
        self.btn_avaliar.setFixedHeight(48)
        self.btn_avaliar.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        self.btn_avaliar.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_avaliar.setEnabled(False)
        self.btn_avaliar.setStyleSheet("""
            QPushButton {
                background: #1D9E75; color: white;
                border: none; border-radius: 6px;
            }
            QPushButton:hover { background: #22b587; }
            QPushButton:disabled { background: #1e1e1e; color: #444; }
        """)
        self.btn_avaliar.clicked.connect(self._avaliar)
        self.lp.addWidget(self.btn_avaliar)

        # Área de resultado
        self.frame_resultado = QFrame()
        self.frame_resultado.setVisible(False)
        self.frame_resultado.setLayout(QVBoxLayout())
        self.lp.addWidget(self.frame_resultado)

        self.lp.addStretch()

    # Ações

    def _detectar(self):
        self.btn_detectar.setEnabled(False)
        self.btn_detectar.setText("Detectando...")
        self.label_status.setText("Lendo hardware da máquina...")

        self.thread_det = DeteccaoThread(self.api_base)
        self.thread_det.concluido.connect(self._hardware_detectado)
        self.thread_det.erro.connect(self._erro_deteccao)
        self.thread_det.start()

    def _hardware_detectado(self, dados: dict):
        self.hardware = dados
        self.label_status.setVisible(False)
        self.btn_detectar.setText("🔄  Re-detectar")
        self.btn_detectar.setEnabled(True)
        self.btn_avaliar.setEnabled(True)

        # Limpar grid
        while self.grid_hardware.count():
            item = self.grid_hardware.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # Montar cards
        itens = [
            ("RAM",           f"{dados.get('ram_gb', '—')} GB",            True),
            ("Armazenamento", f"{dados.get('armazenamento_gb', '—')} GB",   True),
            ("Bateria",       f"{dados.get('bateria_saude_pct', '—')}%",    (dados.get('bateria_saude_pct') or 0) >= 60),
            ("Processador",   f"{dados.get('processador_geracao', '—')}ª",  True),
            ("Idade",         f"{dados.get('idade_anos', '—')} anos",       (dados.get('idade_anos') or 0) <= 8),
            ("Cooler",        dados.get('cooler_ok', '—'),                  dados.get('cooler_ok') == 'sim'),
            ("Placa-mãe",     dados.get('placa_mae_ok', '—'),               dados.get('placa_mae_ok') == 'sim'),
            ("Teclado",       dados.get('teclado_ok', '—'),                 dados.get('teclado_ok') == 'sim'),
        ]

        for i, (label, valor, ok) in enumerate(itens):
            card = HardwareCard(label, valor, ok)
            self.grid_hardware.addWidget(card, i // 4, i % 4)

    def _erro_deteccao(self, msg: str):
        self.label_status.setText(f"Erro: {msg}")
        self.label_status.setStyleSheet("color: #D85A30;")
        self.btn_detectar.setEnabled(True)
        self.btn_detectar.setText("🔍  Tentar novamente")

    def _avaliar(self):
        self.btn_avaliar.setEnabled(False)
        self.btn_avaliar.setText("Classificando...")

        payload = {
            "device_id":      self.campo_id.text() or None,
            "tela_condicao":  self.combo_tela.currentText(),
            "condicao_geral": self.combo_geral.currentText(),
        }

        self.thread_av = AvaliacaoThread(self.api_base, payload)
        self.thread_av.concluido.connect(self._mostrar_resultado)
        self.thread_av.erro.connect(self._erro_avaliacao)
        self.thread_av.start()

    def _mostrar_resultado(self, resultado: dict):
        self.btn_avaliar.setEnabled(True)
        self.btn_avaliar.setText("✅  Avaliar Dispositivo")
        self.frame_resultado.setVisible(True)

        layout = self.frame_resultado.layout()
        while layout.count():
            item = layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        layout.addWidget(ResultadoWidget(resultado))

    def _erro_avaliacao(self, msg: str):
        self.btn_avaliar.setEnabled(True)
        self.btn_avaliar.setText("✅  Avaliar Dispositivo")
        lbl = QLabel(f"❌ Erro: {msg}")
        lbl.setStyleSheet("color: #D85A30; font-size: 10pt;")
        self.lp.addWidget(lbl)

    # Helper

    def _lbl(self, texto: str) -> QLabel:
        lbl = QLabel(texto)
        lbl.setFont(QFont("Segoe UI", 10))
        lbl.setStyleSheet("color: #aaa;")
        return lbl

    def _combo(self, opcoes: list) -> QComboBox:
        cb = QComboBox()
        cb.addItems(opcoes)
        cb.setFixedHeight(36)
        cb.setStyleSheet("""
            QComboBox {
                background: #161616; border: 1px solid #2a2a2a;
                border-radius: 4px; color: #e8e8e0;
                padding: 4px 10px; font-size: 10pt;
            }
            QComboBox::drop-down { border: none; }
            QComboBox QAbstractItemView {
                background: #1e1e1e; color: #e8e8e0;
                selection-background-color: #1D9E75;
            }
        """)
        return cb