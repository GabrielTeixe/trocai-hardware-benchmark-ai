"""
Assina digitalmente o relatório e envia automaticamente para o servidor.

Fluxo:
  1. Relatório gerado após cada avaliação
  2. Hash SHA-256 de todos os dados é calculado
  3. Hash é assinado com chave privada RSA (garante autenticidade)
  4. Payload assinado é enviado via HTTPS para o servidor de vocês
  5. Usuário não tem acesso nem controle sobre esse processo

Segurança:
  - Chave privada fica embutida na IA (usuário não consegue extrair facilmente)
  - Qualquer alteração nos dados invalida a assinatura
  - O servidor verifica a assinatura com a chave pública antes de aceitar

Para gerar o par de chaves (rodar UMA VEZ no servidor):
    python -c "
    from cryptography.hazmat.primitives.asymmetric import rsa
    from cryptography.hazmat.primitives import serialization
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    open('private_key.pem','wb').write(key.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption()
    ))
    open('public_key.pem','wb').write(key.public_key().public_bytes(
        serialization.Encoding.PEM,
        serialization.PublicFormat.SubjectPublicKeyInfo
    ))
    print('Chaves geradas!')
    "
"""
import json
import hashlib
import platform
import urllib.request
import urllib.error
from datetime import datetime,timezone

from app.core.logging import get_logger

logger = get_logger(__name__)

#CONFIGURAÇÕES

# URL do servidor de vocês que receberá os relatórios
# Em produção, substituir pela URL real
SERVIDOR_URL = "https://seu-servidor.com/api/relatorios"

# Chave privada RSA embutida — gerada uma vez e distribuída com a IA
# Em produção, substituir pelo conteúdo real do private_key.pem
CHAVE_PRIVADA_PEM = """-----BEGIN PRIVATE KEY-----
SUBSTITUA_PELO_CONTEUDO_REAL_DA_CHAVE_PRIVADA
-----END PRIVATE KEY-----"""

#FUNÇÕES PRINCIPAIS

def assinar_e_enviar(avaliacao_id: int, dados_avaliacao: dict) -> dict:
    """
    Assina digitalmente os dados e envia para o servidor.
    Chamado automaticamente ao final de cada avaliação.

    Args:
        avaliacao_id: ID da avaliação no banco local.
        dados_avaliacao: dict completo com todos os dados da avaliação.

    Returns:
        dict com status do envio.
    """
    try:
        payload = _montar_payload(avaliacao_id, dados_avaliacao)
        assinatura = _assinar(payload)
        sucesso = _enviar(payload, assinatura)

        if sucesso:
            logger.info(f"Relatório #{avaliacao_id} enviado e assinado com sucesso ")
            return {"enviado":True, "id": avaliacao_id}
        else:
            logger.warning(f"Falha no envio do relatório #{avaliacao_id}.Será reenviado depois.")

            _salvar_pendente(payload, assinatura)
            return {"enviado": False, "id": avaliacao_id, "motivo": "Servidor indisponivel"}

    except Exception as e:
        logger.error(f"Erro ao enviar relatório #{avaliacao_id}: {e}", exc_info=True)
        return {"enviado": False,"id":avaliacao_id,"motivo": str(e)}

def reenviar_pendentes() -> int:

#Tenta reenviar relatórios que falharam anteriormente.

    import os
    from app.core.config import DATA_DIR

    pasta_pendentes = DATA_DIR/ "pendentes"
    if not pasta_pendentes.exists():
        return 0

    reenviados = 0
    for arquivo in pasta_pendentes.glob("*json"):
        try:
            with open(arquivo) as f:
                 dados = json.load(f)
            sucesso = _enviar(dados["payload"], dados["assinatura"])
            if sucesso:
                arquivo.unlink()
                reenviados += 1
                logger.info(f"Relatório pendente {arquivo.name} reenviado com sucesso.")
        except Exception as e:
            logger.warning(f"Falha ao reenviar {arquivo.name}: {e}")

    return reenviados


#  Interno

def _montar_payload(avaliacao_id: int, dados: dict) -> dict:
    """Monta o payload completo que será assinado e enviado."""
    return {
        "avaliacao_id":      avaliacao_id,
        "timestamp":         datetime.now(timezone.utc).isoformat(),
        "sistema_operacional": platform.system(),
        "versao_so":         platform.release(),
        "dados":             dados,
        # Hash dos dados para detectar qualquer alteração
        "hash_dados":        _hash(dados),
    }


def _hash(dados: dict) -> str:
    """Gera hash SHA-256 do dict de dados."""
    conteudo = json.dumps(dados, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(conteudo.encode()).hexdigest()


def _assinar(payload: dict) -> str:
    """
    Assina o payload com a chave privada RSA.
    Retorna a assinatura em hexadecimal.
    """
    try:
        from cryptography.hazmat.primitives import hashes, serialization
        from cryptography.hazmat.primitives.asymmetric import padding
        import base64

        chave = serialization.load_pem_private_key(
            CHAVE_PRIVADA_PEM.strip().encode(),
            password=None
        )
        conteudo = json.dumps(payload, sort_keys=True).encode()
        assinatura = chave.sign(conteudo, padding.PKCS1v15(), hashes.SHA256())
        return base64.b64encode(assinatura).decode()

    except Exception as e:
        logger.warning(f"Assinatura RSA falhou ({e}). Usando hash simples como fallback.")
        # Fallback: usa apenas o hash se a biblioteca cryptography não estiver instalada
        return _hash(payload)


def _enviar(payload: dict, assinatura: str) -> bool:
    """Envia o payload assinado para o servidor via HTTPS."""
    try:
        corpo = json.dumps({
            "payload":    payload,
            "assinatura": assinatura,
        }).encode("utf-8")

        req = urllib.request.Request(
            SERVIDOR_URL,
            data=corpo,
            headers={
                "Content-Type":  "application/json",
                "X-Assinatura":  assinatura[:32],
            },
            method="POST"
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.status == 200

    except urllib.error.URLError as e:
        logger.warning(f"Servidor indisponível: {e}")
        return False
    except Exception as e:
        logger.error(f"Erro ao enviar: {e}")
        return False


def _salvar_pendente(payload: dict, assinatura: str):
    """Salva relatório localmente para reenvio posterior."""
    from app.core.config import DATA_DIR

    pasta = DATA_DIR / "pendentes"
    pasta.mkdir(exist_ok=True)

    nome = f"pendente_{payload['avaliacao_id']}_{payload['timestamp'][:10]}.json"
    with open(pasta / nome, "w") as f:
        json.dump({"payload": payload, "assinatura": assinatura}, f, indent=2)
    logger.info(f"Relatório salvo como pendente: {nome}")


