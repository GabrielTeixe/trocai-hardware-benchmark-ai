"""
Detecção automática de hardware do dispositivo.
Lê os componentes diretamente do sistema operacional.

Detectado automaticamente:
   ram_gb, armazenamento_gb, bateria_saude_pct
   processador_geracao, idade_anos
   cooler_ok, placa_mae_ok, teclado_ok

"""

import os
import re
import platform
import subprocess
from datetime import datetime
from dataclasses import dataclass, field, asdict

from app.core.config import TEMP_CPU_LIMITE
from app.core.logging import get_logger

logger = get_logger(__name__)

try:
    import psutil
    PSUTIL_OK = True
except ImportError:
    PSUTIL_OK = False
    logger.warning("psutil não instalado. Instale com: pip install psutil")

try:
    import cpuinfo
    CPUINFO_OK = True
except ImportError:
    CPUINFO_OK = False
    logger.warning("py-cpuinfo não instalado. Instale com: pip install py-cpuinfo")

try:
    import wmi
    WMI_OK = platform.system() == "Windows"
except ImportError:
    WMI_OK = False


@dataclass
class ResultadoDeteccao:
    ram_gb: float | None               = None
    armazenamento_gb: float | None     = None
    bateria_saude_pct: float | None    = None
    processador_geracao: int | None    = None
    processador_nome: str | None       = None
    idade_anos: float | None           = None
    cooler_ok: str | None              = None
    placa_mae_ok: str | None           = None
    teclado_ok: str | None             = None
    tela_condicao: str | None          = None   # sempre None — inspeção física
    condicao_geral: str | None         = None   # sempre None — inspeção física
    sistema_operacional: str           = ""
    erros: list[str]                   = field(default_factory=list)
    avisos: list[str]                  = field(default_factory=list)
    campos_pendentes: list[str]        = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)

    def pronto_para_classificar(self) -> bool:
        obrigatorios = [
            "ram_gb", "armazenamento_gb", "bateria_saude_pct",
            "processador_geracao", "idade_anos", "cooler_ok",
            "placa_mae_ok", "teclado_ok", "tela_condicao", "condicao_geral"
        ]
        return all(getattr(self, c) is not None for c in obrigatorios)


class DetectorHardware:

    def detectar(self) -> ResultadoDeteccao:
        r = ResultadoDeteccao()
        r.sistema_operacional = platform.system()
        self._ram(r)
        self._armazenamento(r)
        self._bateria(r)
        self._processador(r)
        self._idade(r)
        self._cooler(r)
        self._placa_mae(r)
        self._teclado(r)
        self._pendentes(r)
        return r

    def _ram(self, r):
        if not PSUTIL_OK:
            r.erros.append("psutil não instalado — RAM não detectada.")
            return
        try:
            r.ram_gb = round(psutil.virtual_memory().total / (1024 ** 3), 1)
        except Exception as e:
            r.erros.append(f"Erro ao ler RAM: {e}")

    def _armazenamento(self, r):
        if not PSUTIL_OK:
            r.erros.append("psutil não instalado — armazenamento não detectado.")
            return
        for caminho in ("/", "C:\\"):
            try:
                r.armazenamento_gb = round(psutil.disk_usage(caminho).total / (1024 ** 3), 1)
                return
            except Exception:
                continue
        r.erros.append("Erro ao ler armazenamento.")

    def _bateria(self, r):
        saude = self._saude_windows() or self._saude_linux() or self._saude_psutil()
        if saude is not None:
            r.bateria_saude_pct = saude
        else:
            r.erros.append("Saúde da bateria não detectada.")

    def _saude_windows(self):
        if platform.system() != "Windows":
            return None
        try:
            cmd = (
                'powershell -Command "$b=Get-WmiObject BatteryFullChargedCapacity;'
                '$d=Get-WmiObject BatteryStaticData;'
                'if($b -and $d){'
                '$f=($b|Measure -Property FullChargedCapacity -Max).Maximum;'
                '$design=($d|Measure -Property DesignedCapacity -Max).Maximum;'
                '[math]::Round($f/$design*100,1)}else{-1}"'
            )
            v = float(subprocess.check_output(cmd, shell=True, timeout=10).decode().strip())
            return v if v > 0 else None
        except Exception:
            return None

    def _saude_linux(self):
        if platform.system() != "Linux":
            return None
        try:
            base = "/sys/class/power_supply"
            for bat in os.listdir(base):
                pasta = os.path.join(base, bat)
                full   = self._ler(os.path.join(pasta, "energy_full"))
                design = self._ler(os.path.join(pasta, "energy_full_design"))
                if full and design:
                    return round(min(float(full) / float(design) * 100, 100.0), 1)
        except Exception:
            pass
        return None

    def _saude_psutil(self):
        if not PSUTIL_OK:
            return None
        try:
            bat = psutil.sensors_battery()
            return round(bat.percent, 1) if bat else None
        except Exception:
            return None

    def _processador(self, r):
        nome = None
        if CPUINFO_OK:
            try:
                info = cpuinfo.get_cpu_info()
                nome = info.get("brand_raw") or info.get("brand")
            except Exception:
                pass
        if not nome and WMI_OK:
            try:
                nome = wmi.WMI().Win32_Processor()[0].Name.strip()
            except Exception:
                pass
        if not nome and platform.system() == "Linux":
            try:
                with open("/proc/cpuinfo") as f:
                    for linha in f:
                        if "model name" in linha:
                            nome = linha.split(":")[1].strip()
                            break
            except Exception:
                pass
        if not nome:
            nome = platform.processor() or None

        if nome:
            r.processador_nome = nome
            r.processador_geracao = self._geracao(nome)
            if r.processador_geracao is None:
                r.avisos.append(f"Geração não reconhecida para '{nome}'. Informe manualmente.")
        else:
            r.erros.append("Processador não detectado.")

    def _geracao(self, nome: str) -> int | None:
        n = nome.lower()
        m = re.search(r"i[3579][-\s](\d{1,2})\d{3}", n)
        if m:
            return int(m.group(1))
        if "core ultra" in n:
            return 14
        m = re.search(r"ryzen\s+\d\s+(\d)\d{3}", n)
        if m:
            return int(m.group(1))
        for chip, gen in {"m1": 1, "m2": 2, "m3": 3, "m4": 4}.items():
            if chip in n:
                return gen
        if "celeron" in n or "pentium" in n:
            return 3
        return None

    def _idade(self, r):
        data = None
        if platform.system() == "Windows":
            data = self._data_bios_windows()
        elif platform.system() == "Linux":
            data = self._data_bios_linux()
        if data:
            r.idade_anos = round(max((datetime.now() - data).days / 365.25, 0), 1)
        else:
            r.avisos.append("Data de fabricação não detectada. Informe a idade manualmente.")

    def _data_bios_windows(self):
        if WMI_OK:
            try:
                data_str = wmi.WMI().Win32_BIOS()[0].ReleaseDate[:8]
                return datetime.strptime(data_str, "%Y%m%d")
            except Exception:
                pass
        try:
            saida = subprocess.check_output("wmic bios get releasedate",
                                             shell=True, timeout=8).decode(errors="ignore")
            for linha in saida.splitlines():
                linha = linha.strip()
                if len(linha) >= 8 and linha[:8].isdigit():
                    return datetime.strptime(linha[:8], "%Y%m%d")
        except Exception:
            pass
        return None

    def _data_bios_linux(self):
        for caminho in ("/sys/class/dmi/id/bios_date", "/sys/class/dmi/id/board_date"):
            conteudo = self._ler(caminho)
            if conteudo:
                for fmt in ("%m/%d/%Y", "%Y-%m-%d", "%d/%m/%Y"):
                    try:
                        return datetime.strptime(conteudo, fmt)
                    except ValueError:
                        continue
        return None

    def _cooler(self, r):
        temp = None
        if PSUTIL_OK:
            try:
                temps = psutil.sensors_temperatures()
                if temps:
                    for sensor in ("coretemp", "k10temp", "cpu_thermal", "acpitz"):
                        if sensor in temps:
                            valores = [t.current for t in temps[sensor] if t.current > 0]
                            if valores:
                                temp = round(max(valores), 1)
                                break
            except Exception:
                pass

        if temp is None:
            r.cooler_ok = "sim"
            r.avisos.append("Temperatura não detectável. Cooler assumido OK — verifique fisicamente.")
        elif temp > TEMP_CPU_LIMITE:
            r.cooler_ok = "nao"
            r.avisos.append(f"CPU a {temp}°C — possível falha no cooler.")
        else:
            r.cooler_ok = "sim"
            r.avisos.append(f"Temperatura CPU: {temp}°C.")

    def _placa_mae(self, r):
        r.placa_mae_ok = "sim"
        r.avisos.append("Placa-mãe: POST confirmado pela inicialização do SO.")

    def _teclado(self, r):
        encontrado = False
        so = platform.system()
        if so == "Windows":
            if WMI_OK:
                try:
                    encontrado = len(wmi.WMI().Win32_Keyboard()) > 0
                except Exception:
                    encontrado = True
            else:
                try:
                    saida = subprocess.check_output("wmic path Win32_Keyboard get Description",
                                                     shell=True, timeout=8).decode(errors="ignore")
                    encontrado = "keyboard" in saida.lower()
                except Exception:
                    encontrado = True
        elif so == "Linux":
            try:
                with open("/proc/bus/input/devices") as f:
                    encontrado = "keyboard" in f.read().lower()
            except Exception:
                encontrado = True
        elif so == "Darwin":
            try:
                saida = subprocess.check_output(["ioreg", "-r", "-c", "IOHIDKeyboard"],
                                                 timeout=8).decode(errors="ignore")
                encontrado = "IOHIDKeyboard" in saida
            except Exception:
                encontrado = True
        else:
            encontrado = True

        r.teclado_ok = "sim" if encontrado else "nao"
        if not encontrado:
            r.avisos.append("Teclado não detectado pelo sistema operacional.")

    def _pendentes(self, r):
        todos = [
            "ram_gb", "armazenamento_gb", "bateria_saude_pct",
            "processador_geracao", "idade_anos", "cooler_ok",
            "placa_mae_ok", "teclado_ok", "tela_condicao", "condicao_geral"
        ]
        r.campos_pendentes = [c for c in todos if getattr(r, c) is None]

    @staticmethod
    def _ler(caminho: str) -> str | None:
        try:
            with open(caminho) as f:
                return f.read().strip()
        except Exception:
            return None