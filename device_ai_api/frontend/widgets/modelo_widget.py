import requests
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QFrame, QTextEdit
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QFont, QColor


class TreinarThread(QThread):
    concluido = pyqtSignal(dict)
    erro      = pyqtSignal(str)

    def __init__(self, api_base):
        super().__init__()
        self.api_base = api_base

    def run(self):
        try:
            r = requests.post(f"{self.api_base}/modelo/treinar", timeout=300)
            self.concluido.emit(r.json())
        except Exception as e:
            self.erro.emit(str(e))


class StatusThread(QThread):
    concluido = pyqtSignal(dict)

    def __init__(self, api_base):
        super().__init__()
        self.api_base = api_base

    def run(self):
        try:
            r = requests.get(f"{self.api_base}/modelo/status", timeout=10)
            self.concluido.emit(r.json())
        except Exception:
            pass


class ModeloWidget(QWidget):
    def __init__(self, api_base: str):
        super().__init__()
        self.api_base = api_base
        self._construir()
        self._atualizar_status()

    def _construir(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(20)

        # Título
        titulo = QLabel("Modelo ML")
        titulo.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        titulo.setStyleSheet("color: #e8e8e0;")
        layout.addWidget(titulo)

        sub = QLabel("Treine ou re-treine o modelo com os dados disponíveis.")
        sub.setFont(QFont("Segoe UI", 10))
        sub.setStyleSheet("color: #555;")
        layout.addWidget(sub)

        # Cards de status
        frame_cards = QFrame()
        frame_cards.setStyleSheet("background: transparent;")
        cards_layout = QHBoxLayout(frame_cards)
        cards_layout.setContentsMargins(0, 0, 0, 0)
        cards_layout.setSpacing(8)

        self.cards = {}
        for chave, label in [
            ("status",        "Status"),
            ("acuracia_treino","Acurácia Treino"),
            ("acuracia_teste", "Acurácia Teste"),
            ("total_amostras", "Amostras"),
        ]:
            card = QFrame()
            card.setStyleSheet("""
                QFrame {
                    background: #161616;
                    border: 1px solid #2a2a2a;
                    border-radius: 6px;
                }
            """)
            cl = QVBoxLayout(card)
            cl.setContentsMargins(16, 12, 16, 12)

            lv = QLabel("—")
            lv.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
            lv.setStyleSheet("color: #e8e8e0; border: none;")

            ll = QLabel(label)
            ll.setFont(QFont("Segoe UI", 8))
            ll.setStyleSheet("color: #555; border: none; letter-spacing: 1px;")

            cl.addWidget(lv)
            cl.addWidget(ll)
            cards_layout.addWidget(card)
            self.cards[chave] = lv

        layout.addWidget(frame_cards)

        # Botão treinar
        self.btn_treinar = QPushButton(" Treinar / Re-treinar Modelo")
        self.btn_treinar.setFixedHeight(48)
        self.btn_treinar.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        self.btn_treinar.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_treinar.setStyleSheet("""
            QPushButton {
                background: #185FA5; color: white;
                border: none; border-radius: 6px;
            }
            QPushButton:hover { background: #1a6fc4; }
            QPushButton:disabled { background: #1e1e1e; color: #444; }
        """)
        self.btn_treinar.clicked.connect(self._treinar)
        layout.addWidget(self.btn_treinar)

        # Log
        lbl_log = QLabel("Log de Treinamento")
        lbl_log.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        lbl_log.setStyleSheet("color: #555; letter-spacing: 2px;")
        layout.addWidget(lbl_log)

        self.log = QTextEdit()
        self.log.setReadOnly(True)
        self.log.setFont(QFont("Consolas", 9))
        self.log.setStyleSheet("""
            QTextEdit {
                background: #0a0a0a; border: 1px solid #1e1e1e;
                border-radius: 6px; color: #aaa; padding: 12px;
            }
        """)
        layout.addWidget(self.log)

        # Importância das features
        lbl_imp = QLabel("Importância das Features")
        lbl_imp.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        lbl_imp.setStyleSheet("color: #555; letter-spacing: 2px;")
        layout.addWidget(lbl_imp)

        self.frame_imp = QFrame()
        self.frame_imp.setStyleSheet("background: transparent;")
        self.layout_imp = QVBoxLayout(self.frame_imp)
        self.layout_imp.setContentsMargins(0, 0, 0, 0)
        self.layout_imp.setSpacing(6)
        layout.addWidget(self.frame_imp)

    def _treinar(self):
        self.btn_treinar.setEnabled(False)
        self.btn_treinar.setText("Treinando...")
        self.log.clear()
        self.log.append(">> Iniciando treinamento em background...")

        self.thread_tr = TreinarThread(self.api_base)
        self.thread_tr.concluido.connect(self._treino_concluido)
        self.thread_tr.erro.connect(self._treino_erro)
        self.thread_tr.start()

        self._polling()

    def _polling(self):
        """Verifica status a cada 3s enquanto treina."""
        self.thread_st = StatusThread(self.api_base)
        self.thread_st.concluido.connect(self._atualizar_cards)
        self.thread_st.start()

    def _treino_concluido(self, dados: dict):
        self.btn_treinar.setEnabled(True)
        self.btn_treinar.setText("  Treinar / Re-treinar Modelo")
        self.log.append(f">> ✅ Treinamento concluído!")
        self.log.append(f">> Acurácia treino: {dados.get('acuracia_treino','—')}")
        self.log.append(f">> Amostras: {dados.get('amostras_reais', 0)} reais")
        self._atualizar_status()

    def _treino_erro(self, msg: str):
        self.btn_treinar.setEnabled(True)
        self.btn_treinar.setText("  Treinar / Re-treinar Modelo")
        self.log.append(f">> ❌ Erro: {msg}")

    def _atualizar_status(self):
        self.thread_st = StatusThread(self.api_base)
        self.thread_st.concluido.connect(self._atualizar_cards)
        self.thread_st.start()

    def _atualizar_cards(self, status: dict):
        treinado = status.get("treinado", False)
        self.cards["status"].setText("✅ Treinado" if treinado else "❌ Não treinado")
        self.cards["status"].setStyleSheet(
            f"color: {'#1D9E75' if treinado else '#D85A30'}; border: none;"
        )
        acc_tr = status.get("acuracia_treino", 0)
        acc_te = status.get("acuracia_teste",  0)
        total  = status.get("total_amostras",  0)
        self.cards["acuracia_treino"].setText(f"{acc_tr*100:.1f}%" if acc_tr else "—")
        self.cards["acuracia_teste"].setText(f"{acc_te*100:.1f}%"  if acc_te else "—")
        self.cards["total_amostras"].setText(str(total))

        # Importâncias
        importancias = status.get("importancia_features", {})
        if importancias:
            self._desenhar_importancias(importancias)

    def _desenhar_importancias(self, importancias: dict):
        # Limpar
        while self.layout_imp.count():
            item = self.layout_imp.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        sorted_imp = sorted(importancias.items(), key=lambda x: x[1], reverse=True)
        max_val    = max(v for _, v in sorted_imp) or 1

        for feat, imp in sorted_imp[:8]:
            row = QHBoxLayout()
            lbl = QLabel(feat)
            lbl.setFixedWidth(200)
            lbl.setFont(QFont("Segoe UI", 9))
            lbl.setStyleSheet("color: #aaa;")

            barra_bg = QFrame()
            barra_bg.setFixedHeight(8)
            barra_bg.setStyleSheet("background: #1e1e1e; border-radius: 4px;")

            largura = max(int((imp / max_val) * 200), 4)
            barra   = QFrame(barra_bg)
            barra.setFixedHeight(8)
            barra.setFixedWidth(largura)
            barra.setStyleSheet("background: #185FA5; border-radius: 4px;")

            lbl_v = QLabel(f"{imp:.4f}")
            lbl_v.setFixedWidth(55)
            lbl_v.setFont(QFont("Consolas", 8))
            lbl_v.setStyleSheet("color: #555;")
            lbl_v.setAlignment(Qt.AlignmentFlag.AlignRight)

            row.addWidget(lbl)
            row.addWidget(barra_bg, 1)
            row.addWidget(lbl_v)

            container = QWidget()
            container.setLayout(row)
            self.layout_imp.addWidget(container)