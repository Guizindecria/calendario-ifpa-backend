"""
seguranca.py
------------
Hash de senha (bcrypt) e emissão/validação de token (JWT).

Nenhuma senha é armazenada em texto puro em nenhum momento:
o que vai para o banco é sempre o hash.
"""

# Biblioteca que gera e confere hashes de senha de forma segura
import bcrypt

# jwt cria/decodifica tokens; JWTError captura token inválido ou expirado
from jose import jwt, JWTError

# timezone é usado para gerar a expiração em UTC de forma explícita
from datetime import datetime, timedelta, timezone

# Configurações globais (JWT_SECRET, JWT_EXPIRE_MINUTES)
from app.core.config import settings


def hash_senha(senha: str) -> str:
    """Recebe a senha em texto puro e devolve o hash bcrypt para salvar no banco."""

    # .encode() converte a string para bytes (bcrypt exige bytes)
    # gensalt() gera um salt aleatório, deixando cada hash único —
    #   duas pessoas com a mesma senha têm hashes diferentes
    # .decode() volta para string, para gravar em coluna de texto
    return bcrypt.hashpw(senha.encode(), bcrypt.gensalt()).decode()


def verificar_senha(senha: str, hash_armazenado: str) -> bool:
    """Compara a senha digitada com o hash salvo no banco."""

    # checkpw() refaz o hash usando o salt embutido no hash armazenado
    # e compara os dois — nunca há comparação de texto puro
    return bcrypt.checkpw(senha.encode(), hash_armazenado.encode())


def criar_token(id_usuario: int, perfil: str) -> str:
    """Gera um token JWT assinado com os dados do usuário autenticado."""

    # Payload: dados que ficam dentro do token.
    # São legíveis por quem tiver o token, mas não podem ser alterados
    # sem invalidar a assinatura — por isso nunca colocamos a senha aqui.
    payload = {
        "sub": str(id_usuario),  # "sub" (subject) = identificador do usuário
        "perfil": perfil,        # perfil vindo da coluna tipo_perfil
        # "exp" = momento de expiração. datetime.now(timezone.utc) substitui
        # datetime.utcnow(), que está depreciado a partir do Python 3.12.
        "exp": datetime.now(timezone.utc) + timedelta(minutes=settings.JWT_EXPIRE_MINUTES),
    }

    # Assina o payload com a chave secreta usando o algoritmo HS256
    return jwt.encode(payload, settings.JWT_SECRET, algorithm="HS256")


def decodificar_token(token: str) -> dict | None:
    """Valida e decodifica um JWT. Devolve o payload, ou None se for inválido."""

    try:
        # algorithms=["HS256"] garante que só aceitamos tokens assinados
        # com esse algoritmo — evita ataques de troca de algoritmo
        return jwt.decode(token, settings.JWT_SECRET, algorithms=["HS256"])

    except JWTError:
        # Token adulterado, expirado ou malformado cai aqui
        return None
