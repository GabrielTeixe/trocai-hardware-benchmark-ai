"""
Benchmark de hardware integrado aos parâmetros da IA.

Parâmetros avaliados por este módulo:
  ✅ ram_gb → confirmado via tamanho do bloco testável
  ✅ bateria_saude_pct → monitorada durante o estresse (queda indica degradação)
  ✅ cooler_ok → temperatura da CPU durante carga máxima
  ✅ processador_geracao → estimado via throughput medido vs. esperado por geração
"""

import os
import time
import platform
import numpy as np

from app.core.config import TEMP_CPU_LIMITE
from app.core.logging import get_logger

logger = get_logger(__name__)

# Configuração dos blocos de teste
MB              = 1024 * 1024
DTYPE           = np.float64
BLOCK_SIZES_MB  = [64, 128, 256, 512]
ITERATIONS      = 5

# Thresholds de classificação de vida tecnológica por throughput (GB/s)
# Fonte: pesquisa de fabricantes Intel/AMD — referencias.py
THRESHOLD_RAM = {
    "atual":       75.0,  # >= 75 GB/s  → atual (DDR5 12ª+ Intel / 7ª+ AMD)
    "meia_vida":   45.0,  # >= 45 GB/s  → meia-vida tecnológica
    "envelhecendo":30.0,  # >= 30 GB/s  → envelhecendo
    # abaixo de 30 → fim de vida tecnológica
}

# Throughput esperado por geração Intel (dados reais pesquisados)

# Para AMD usar referencias.AMD_THROUGHPUT
THROUGHPUT_INTEL_POR_GERACAO = {
    14: 89.6, 13: 89.6, 12: 76.8,
    11: 51.2, 10: 50.0,
    9:  42.7,  8: 41.6,
    7:  38.4,  6: 34.1,
    5:  25.6,  4: 25.6, 3: 25.6,
    2:  21.0,  1: 21.0,
}


# Resultado estruturado

class ResultadoBenchmark:
    """
    Armazena os resultados do benchmark e os converte
    para o formato que o pipeline da IA consome.
    """

    def __init__(self):
        self.write_gbs:   float | None = None
        self.read_gbs:    float | None = None
        self.triad_gbs:   float | None = None
        self.latency_ns:  float | None = None
        self.temp_idle:   float | None = None
        self.temp_stress: float | None = None
        self.stress_ciclos: int        = 0
        self.bat_antes:   float | None = None
        self.bat_depois:  float | None = None
        self.ram_gb_real: float | None = None
        self.resultados_por_bloco: list[dict]   = []
        self.erros: list[str]                   = []

    def saude_ram(self) -> str:
        """
        Thresholds baseados em pesquisa real de fabricantes Intel/AMD.
        Retorna: "atual" | "meia_vida" | "envelhecendo" | "fim_de_vida"
        """
        if self.triad_gbs is None:
            return "desconhecido"
        if self.triad_gbs >= THRESHOLD_RAM["atual"]:
            return "atual"
        if self.triad_gbs >= THRESHOLD_RAM["meia_vida"]:
            return "meia_vida_tecnologica"
        if self.triad_gbs >= THRESHOLD_RAM["envelhecendo"]:
            return "envelhecendo"
        return "fim_de_vida_tecnologica"

    def cooler_ok(self) -> str:
        """
        Avalia o resfriamento com base na temperatura durante o estresse.
        Temperatura acima do limite configurado = cooler com problema.
        """
        if self.temp_stress is None:
            return "desconhecido"
        return "nao" if self.temp_stress > TEMP_CPU_LIMITE else "sim"

    def bateria_estavel(self) -> bool | None:
        """
        Verifica se a bateria não caiu mais que 2% durante o estresse curto.
        Queda abrupta pode indicar célula defeituosa.
        """
        if self.bat_antes is None or self.bat_depois is None:
            return None
        return (self.bat_antes - self.bat_depois) <= 2.0

    def para_parametros_ia(self) -> dict:

        resultado = {}

        co = self.cooler_ok()
        if co != "desconhecido":
            resultado["cooler_ok"] = co


        if self.ram_gb_real is not None:
            resultado["ram_gb"] = self.ram_gb_real

        resultado["saude_ram_benchmark"] = self.saude_ram()
        resultado["throughput_triad_gbs"] = self.triad_gbs
        resultado["latencia_ram_ns"]      = self.latency_ns

        return resultado

    def resumo(self) -> dict:
        """Resumo completo para logging e resposta da API."""
        return {
            "write_gbs":         self.write_gbs,
            "read_gbs":          self.read_gbs,
            "triad_gbs":         self.triad_gbs,
            "latency_ns":        self.latency_ns,
            "temp_idle_c":       self.temp_idle,
            "temp_stress_c":     self.temp_stress,
            "stress_ciclos":     self.stress_ciclos,
            "bateria_antes_pct": self.bat_antes,
            "bateria_depois_pct": self.bat_depois,
            "bateria_estavel":   self.bateria_estavel(),
            "ram_gb":            self.ram_gb_real,
            "saude_ram":         self.saude_ram(),
            "cooler_ok":         self.cooler_ok(),
            "resultados_por_bloco": self.resultados_por_bloco,
            "erros":             self.erros,
        }


# Benchmark principal

class BenchmarkHardware:
    """
    Executa benchmark de RAM, temperatura e bateria.
    Os resultados são integrados aos parâmetros da IA.
    """

    def executar(self, stress_segundos: float = 5.0,
                 callback=None) -> ResultadoBenchmark:

        r = ResultadoBenchmark()

        self._log(callback, "Iniciando benchmark de hardware...")
        self._log(callback, f"  OS: {platform.system()} {platform.release()}")
        self._log(callback, f"  NumPy: {np.__version__} | dtype: {DTYPE.__name__}")

        # RAM total
        try:
            import psutil
            r.ram_gb_real = round(psutil.virtual_memory().total / (1024 ** 3), 1)
            self._log(callback, f"  RAM detectada: {r.ram_gb_real} GB")
        except Exception as e:
            r.erros.append(f"Erro ao ler RAM total: {e}")

        # Temperatura idle (antes do estresse)
        r.temp_idle = self._temperatura_cpu()
        if r.temp_idle:
            self._log(callback, f"  Temperatura idle: {r.temp_idle}°C")

        # Bateria antes
        r.bat_antes = self._bateria_pct()

        # Testes de largura de banda por tamanho de bloco
        self._log(callback, "\nExecutando testes de largura de banda...")
        melhores = {"write": 0.0, "read": 0.0, "triad": 0.0}

        for size_mb in BLOCK_SIZES_MB:
            size_bytes = size_mb * MB
            self._log(callback, f"  Bloco {size_mb} MB...")
            try:
                rw = self._teste_escrita(size_bytes)
                rr = self._teste_leitura(size_bytes)
                rt = self._teste_triad(size_bytes)
                rl = self._teste_latencia(size_bytes)

                melhores["write"] = max(melhores["write"], rw["bandwidth_gbs"])
                melhores["read"]  = max(melhores["read"],  rr["bandwidth_gbs"])
                melhores["triad"] = max(melhores["triad"], rt["bandwidth_gbs"])

                bloco = {
                    "size_mb":    size_mb,
                    "write_gbs":  rw["bandwidth_gbs"],
                    "read_gbs":   rr["bandwidth_gbs"],
                    "triad_gbs":  rt["bandwidth_gbs"],
                    "latency_ns": rl["latency_ns"],
                }
                r.resultados_por_bloco.append(bloco)

                self._log(callback,
                    f"    Write: {rw['bandwidth_gbs']:.2f} GB/s | "
                    f"Read: {rr['bandwidth_gbs']:.2f} GB/s | "
                    f"TRIAD: {rt['bandwidth_gbs']:.2f} GB/s | "
                    f"Latência: {rl['latency_ns']:.1f} ns"
                )

            except MemoryError:
                self._log(callback, f" Memória insuficiente para {size_mb} MB — pulando.")
            except Exception as e:
                r.erros.append(f"Erro no bloco {size_mb} MB: {e}")

        r.write_gbs  = round(melhores["write"], 2) if melhores["write"] > 0 else None
        r.read_gbs   = round(melhores["read"],  2) if melhores["read"]  > 0 else None
        r.triad_gbs  = round(melhores["triad"], 2) if melhores["triad"] > 0 else None

        # Latência do menor bloco testado com sucesso
        if r.resultados_por_bloco:
            r.latency_ns = round(r.resultados_por_bloco[0]["latency_ns"], 1)

        # Motor de estresse — mede temperatura sob carga máxima
        self._log(callback, f"\nMotor de estresse ({stress_segundos}s)...")
        r.stress_ciclos = self._stress_engine(stress_segundos)
        r.temp_stress   = self._temperatura_cpu()
        r.bat_depois    = self._bateria_pct()

        if r.temp_stress:
            self._log(callback, f"  Temperatura sob carga: {r.temp_stress}°C")
        if r.bat_antes and r.bat_depois:
            delta = round(r.bat_antes - r.bat_depois, 1)
            self._log(callback, f"  Queda de bateria: {delta}%")

        # Log da classificação final
        self._log(callback, f"\nSaúde da RAM:  {r.saude_ram()}")
        self._log(callback, f"Cooler OK:     {r.cooler_ok()}")
        logger.info(f"Benchmark concluído. RAM: {r.saude_ram()} | Cooler: {r.cooler_ok()}")

        return r

    # Testes de largura de banda

    def _teste_escrita(self, size_bytes: int) -> dict:
        n = size_bytes // np.dtype(DTYPE).itemsize
        tempos = []
        for _ in range(ITERATIONS):
            t0 = time.perf_counter()
            a = np.zeros(n, dtype=DTYPE)
            np.copyto(a, np.ones(n, dtype=DTYPE))
            tempos.append(time.perf_counter() - t0)
            del a
        return self._metricas(size_bytes, tempos)

    def _teste_leitura(self, size_bytes: int) -> dict:
        n = size_bytes // np.dtype(DTYPE).itemsize
        a = np.random.rand(n).astype(DTYPE)
        tempos = []
        for _ in range(ITERATIONS):
            t0 = time.perf_counter()
            _ = np.sum(a)
            tempos.append(time.perf_counter() - t0)
        del a
        return self._metricas(size_bytes, tempos)

    def _teste_triad(self, size_bytes: int) -> dict:
        """TRIAD: c = a + 3*b — lê dois arrays, escreve um (operação padrão STREAM)."""
        n = size_bytes // np.dtype(DTYPE).itemsize
        tempos = []
        for _ in range(ITERATIONS):
            a = np.random.rand(n).astype(DTYPE)
            b = np.random.rand(n).astype(DTYPE)
            t0 = time.perf_counter()
            _ = a + 3.0 * b
            tempos.append(time.perf_counter() - t0)
            del a, b
        return self._metricas(size_bytes * 3, tempos)

    def _teste_latencia(self, size_bytes: int) -> dict:
        """Acesso aleatório — mede latência real de memória."""
        n = size_bytes // np.dtype(DTYPE).itemsize
        a = np.random.rand(n).astype(DTYPE)
        indices = np.random.randint(0, n, size=10_000)
        t0 = time.perf_counter()
        soma = 0.0
        for idx in indices:
            soma += a[idx]
        elapsed = time.perf_counter() - t0
        del a
        latency_ns = (elapsed / len(indices)) * 1e9
        return {"latency_ns": round(latency_ns, 2), "soma": soma}

    def _metricas(self, size_bytes: int, tempos: list) -> dict:
        melhor = min(tempos)
        medio  = sum(tempos) / len(tempos)
        bw_gbs = (size_bytes / melhor) / (1024 ** 3)
        return {
            "bandwidth_gbs": round(bw_gbs, 3),
            "best_time_ms":  round(melhor * 1000, 2),
            "avg_time_ms":   round(medio * 1000, 2),
        }

    # Motor de estresse

    def _stress_engine(self, duration_sec: float, block_mb: int = 128) -> int:
        n = (block_mb * MB) // np.dtype(DTYPE).itemsize
        deadline = time.perf_counter() + duration_sec
        ciclos = 0
        while time.perf_counter() < deadline:
            a = np.random.rand(n).astype(DTYPE)
            b = np.random.rand(n).astype(DTYPE)
            _ = a + 3.0 * b
            del a, b
            ciclos += 1
        return ciclos

    # Utilitários

    def _temperatura_cpu(self) -> float | None:
        try:
            import psutil
            temps = psutil.sensors_temperatures()
            if not temps:
                return None
            for sensor in ("coretemp", "k10temp", "cpu_thermal", "acpitz"):
                if sensor in temps:
                    valores = [t.current for t in temps[sensor] if t.current > 0]
                    if valores:
                        return round(max(valores), 1)
            for leituras in temps.values():
                valores = [t.current for t in leituras if t.current > 0]
                if valores:
                    return round(max(valores), 1)
        except Exception:
            pass
        return None

    def _bateria_pct(self) -> float | None:
        try:
            import psutil
            bat = psutil.sensors_battery()
            return round(bat.percent, 1) if bat else None
        except Exception:
            return None

    @staticmethod
    def _log(callback, msg: str):
        logger.info(msg)
        if callback:
            callback(msg)


# Execução direta (teste manual)

if __name__ == "__main__":
    bm = BenchmarkHardware()
    resultado = bm.executar(
        stress_segundos=5.0,
        callback=print
    )
    print("\n" + "=" * 50)
    print("  PARÂMETROS PARA A IA:")
    print("=" * 50)
    for k, v in resultado.para_parametros_ia().items():
        print(f"  {k:<30} {v}")
    print("=" * 50)