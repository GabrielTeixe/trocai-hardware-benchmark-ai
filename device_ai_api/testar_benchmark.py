from app.ml.benchmark import BenchmarkHardware

bm = BenchmarkHardware()
resultado = bm.executar(callback=print)

print("\n--- PARÂMETROS PARA A IA ---")
print(resultado.para_parametros_ia())

print("\n--- RESUMO COMPLETO ---")
import json
print(json.dumps(resultado.resumo(), indent=2))