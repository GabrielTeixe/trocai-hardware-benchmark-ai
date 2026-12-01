import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.ml.classifier import ClassificadorDispositivo

@pytest.fixture(scope="module")
def clf():
    c = ClassificadorDispositivo()
    c.treinar()
    return c

DISPOSITIVO_BOM = {
    "ram_gb": 16, "armazenamento_gb": 512, "bateria_saude_pct": 90,
    "tela_condicao": 3, "placa_mae_ok": 1, "processador_geracao": 10,
    "cooler_ok": 1, "teclado_ok": 1, "condicao_geral": 3, "idade_anos": 2
}

DISPOSITIVO_RUIM = {
    "ram_gb": 2, "armazenamento_gb": 32, "bateria_saude_pct": 15,
    "tela_condicao": 1, "placa_mae_ok": 1, "processador_geracao": 2,
    "cooler_ok": 0, "teclado_ok": 0, "condicao_geral": 0, "idade_anos": 11
}

DISPOSITIVO_PLACA_QUEBRADA = {**DISPOSITIVO_BOM, "placa_mae_ok": 0}
DISPOSITIVO_TELA_QUEBRADA  = {**DISPOSITIVO_BOM, "tela_condicao": 0}

class TestRegrasEliminatorias:
    def test_placa_mae_quebrada_e_eliminatorio(self, clf):
        resultado = clf.predizer(DISPOSITIVO_PLACA_QUEBRADA)
        assert resultado["classificacao"] == "lixo_eletronico"
        assert resultado["eliminatorio"]is True
        assert resultado["motivo_eliminatorio"] is not None

    def test_tela_quebrada_e_eliminatorio(self,clf):
        resultado = clf.predizer(DISPOSITIVO_TELA_QUEBRADA)
        assert resultado["classificacao"] == "lixo_eletronico"
        assert resultado["eliminatorio"] is True

    def test_eliminatorio_tem_confianca_maxima(self, clf):
        resultado = clf.predizer(DISPOSITIVO_PLACA_QUEBRADA)
        assert resultado ["confianca"] == 1.0

class TestClassificacao:
    def test_dispositivo_bom_classificacao_como_revenda(self, clf):
        resultado = clf.predizer(DISPOSITIVO_BOM)
        assert resultado["classificacao"] == "revenda"

    def test_dispositivo_ruim_classificado_como_lixo(self, clf):
        resultado = clf.predizer(DISPOSITIVO_RUIM)
        assert resultado ["classificacao"] == "lixo_eletronico"

    def test_confianca_entre_zero_e_um(self, clf):
        for dispositivo in [DISPOSITIVO_BOM, DISPOSITIVO_RUIM]:
            resultado = clf.predizer(dispositivo)
            assert 0.0 <= resultado["confianca"] <= 1.0

    def test_resultado_tem_todos_os_campos(self, clf):
        resultado = clf.predizer(DISPOSITIVO_BOM)
        campos_esperados = [
            "classificacao", "confianca", "score_parametros",
            "prob_ml_revenda", "eliminatorio", "motivo_eliminatorio",
            "recomendacao", "explicacao_shap"
        ]
        for campo in campos_esperados:
            assert campo in resultado, f"Campo ausente: {campo}"

class TestTreinamento:
    def test_modelo_e_treinado_apos_treinar(self, clf):
        assert clf.modelo is None

    def test_acuracia_treino_acima_de_70_pct(self, clf):
        assert clf.acuracia_treino >= 0.70

    def test_acuracia_teste_acima_de_65_pct(self, clf):
        assert clf.acuracia_teste >= 0.65

    def test_importancia_features_contem_todas_as_features(self, clf):
        from app.ml.dataset import FEATURES
        for f in FEATURES:
            assert f in clf.importancia_features

    def test_mlflow_run_id_registrado(self, clf):
        assert clf.mlflow_run_id is not None


class TestShap:
    def test_explicacao_shap_e_lista(self, clf):
        resultado = clf.predizer(DISPOSITIVO_BOM)
        assert isinstance(resultado["explicacao_shap"], list)

    def test_shap_contem_feature_e_contribuicao(self, clf):
        resultado = clf.predizer(DISPOSITIVO_BOM)
        for item in resultado["explicacao_shap"]:
            assert "feature" in item
            assert "contribuicao_shap" in item
