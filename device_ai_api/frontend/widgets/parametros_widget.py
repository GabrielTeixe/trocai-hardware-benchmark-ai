#Tela de edição dos parâmetros da IA.

import requests
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QFrame, QScrollArea, QTableWidget,
    QTableWidgetItem, QHeaderView, QDoubleSpinBox,
    QMessageBox
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QFont, QColor


class CarregarThread(QThread):
    concluido = pyqtSignal(list)
    erro      = pyqtSignal(str)

    def __init__(self, api_base):
        super().__init__()
        self.api_base = api_base

    def run(self):
        try:
            r = requests.get(f"{self.api_base}/parametros/", timeout=10)
            self.concluido.emit(r.json())
        except Exception as e:
            self.erro.emit(str(e))


class ParametrosWidget(QWidget):
    def __init__(self, api_base: str):
        super().__init__()
        self.api_base = api_base
        self._construir()
        self._carregar()

    def _construir(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(20)

        # Título
        titulo = QLabel("Parâmetros da IA")
        titulo.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        titulo.setStyleSheet("color: #e8e8e0;")
        layout.addWidget(titulo)

        sub = QLabel("Defina os critérios de avaliação. Alterações são salvas automaticamente na memória da IA.")
        sub.setFont(QFont("Segoe UI", 10))
        sub.setStyleSheet("color: #555;")
        sub.setWordWrap(True)
        layout.addWidget(sub)

        # Tabela
        self.tabela = QTableWidget()
        self.tabela.setColumnCount(4)
        self.tabela.setHorizontalHeaderLabels(["Componente", "Tipo", "Mín/Máx Revenda", "Peso"])
        self.tabela.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.tabela.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.tabela.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.tabela.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        self.tabela.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.tabela.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tabela.setAlternatingRowColors(True)
        self.tabela.setStyleSheet("""
            QTableWidget {
                background: #161616; border: 1px solid #2a2a2a;
                border-radius: 6px; color: #e8e8e0; gridline-color: #1e1e1e;
            }
            QTableWidget::item { padding: 8px; }
            QTableWidget::item:selected { background: #1D9E7533; }
            QHeaderView::section {
                background: #111; color: #555; border: none;
                padding: 8px; font-size: 9pt; letter-spacing: 1px;
            }
            QTableWidget::item:alternate { background: #111; }
        """)
        layout.addWidget(self.tabela)

        # Botões
        frame_btn = QFrame()
        frame_btn.setStyleSheet("background: transparent;")
        btn_layout = QHBoxLayout(frame_btn)
        btn_layout.setContentsMargins(0, 0, 0, 0)

        self.btn_restaurar = QPushButton(" Restaurar Padrões")
        self.btn_restaurar.setFixedHeight(38)
        self.btn_restaurar.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_restaurar.setFont(QFont("Segoe UI", 9))
        self.btn_restaurar.setStyleSheet("""
            QPushButton {
                background: #2a1a1a; color: #D85A30;
                border: 1px solid #D85A3044; border-radius: 6px; padding: 0 16px;
            }
            QPushButton:hover { background: #3a1a1a; }
        """)
        self.btn_restaurar.clicked.connect(self._restaurar)

        self.btn_atualizar = QPushButton("Atualizar")
        self.btn_atualizar.setFixedHeight(38)
        self.btn_atualizar.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_atualizar.setFont(QFont("Segoe UI", 9))
        self.btn_atualizar.setStyleSheet("""
            QPushButton {
                background: #1a1a2a; color: #185FA5;
                border: 1px solid #185FA544; border-radius: 6px; padding: 0 16px;
            }
            QPushButton:hover { background: #1a1a3a; }
        """)
        self.btn_atualizar.clicked.connect(self._carregar)

        btn_layout.addWidget(self.btn_restaurar)
        btn_layout.addWidget(self.btn_atualizar)
        btn_layout.addStretch()
        layout.addWidget(frame_btn)

    def _carregar(self):
        self.thread = CarregarThread(self.api_base)
        self.thread.concluido.connect(self._popular_tabela)
        self.thread.erro.connect(lambda e: print(f"Erro parâmetros: {e}"))
        self.thread.start()

    def _popular_tabela(self, parametros: list):
        self.tabela.setRowCount(len(parametros))
        for i, p in enumerate(parametros):
            nome  = p.get("descricao", p.get("nome", ""))
            tipo  = p.get("tipo", "")
            peso  = p.get("peso", 1.0)
            elim  = p.get("eliminatorio", False)

            if p.get("tipo") == "numerico":
                minmax = p.get("minimo_revenda", p.get("maximo_revenda", "—"))
                unidade = p.get("unidade", "")
                val_str = f"{minmax} {unidade}".strip()
            else:
                val_str = "Categórico"

            self.tabela.setItem(i, 0, QTableWidgetItem(nome))
            self.tabela.setItem(i, 1, QTableWidgetItem(tipo))
            self.tabela.setItem(i, 2, QTableWidgetItem(val_str))

            item_peso = QTableWidgetItem(f"{peso:.1f}")
            item_peso.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.tabela.setItem(i, 3, item_peso)

            if elim:
                for col in range(4):
                    item = self.tabela.item(i, col)
                    if item:
                        item.setForeground(QColor("#D85A30"))

    def _restaurar(self):
        resp = QMessageBox.question(
            self, "Confirmar",
            "Restaurar todos os parâmetros para o padrão?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if resp == QMessageBox.StandardButton.Yes:
            try:
                requests.post(f"{self.api_base}/parametros/restaurar", timeout=10)
                self._carregar()
                QMessageBox.information(self, "Sucesso", "Parâmetros restaurados.")
            except Exception as e:
                QMessageBox.critical(self, "Erro", str(e))