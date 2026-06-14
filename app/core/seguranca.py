# Importa a biblioteca bcrypt, usada para gerar e verificar hashes de senha de forma segura
import bcrypt

# Importa o módulo jwt para criar/decodificar tokens JWT, e JWTError para capturar erros de token inválido
from jose import jwt, JWTError

# Importa datetime para obter a hora atual e timedelta para calcular o tempo de expiração do token
from datetime import datetime, timedelta

# Importa as configurações globais (JWT_SECRET, JWT_EXPIRE_MINUTES)
from app.core.config import settings


def hash_senha(senha: str) -> str:
    """Recebe a senha em texto puro e retorna o hash bcrypt para salvar no banco."""

    # senha.encode() converte a string para bytes (bcrypt exige bytes)
    # bcrypt.gensalt() gera um salt aleatório para tornar cada hash único
    # bcrypt.hashpw() combina a senha com o salt e gera o hash
    # .decode() converte o resultado de bytes de volta para string (para salvar no BD)
    return bcrypt.hashpw(senha.encode(), bcrypt.gensalt()).decode()


def verificar_senha(senha: str, hash_armazenado: str) -> bool:
    """Compara a senha digitada pelo usuário com o hash salvo no banco.
    Retorna True se a senha estiver correta, False caso contrário."""

    # senha.encode() converte a senha digitada para bytes
    # hash_armazenado.encode() converte o hash do BD para bytes
    # bcrypt.checkpw() refaz o hash internamente e compara — nunca compara texto puro
    return bcrypt.checkpw(senha.encode(), hash_armazenado.encode())


def criar_token(id_usuario: int, perfil: str) -> str:
    """Gera um token JWT assinado com as informações do usuário autenticado."""

    # Monta o payload (dados que ficam dentro do token, visíveis mas não alteráveis)
    payload = {
        "sub": str(id_usuario),   # "sub" (subject) = identificador do usuário; deve ser string
        "perfil": perfil,         # perfil do usuário: 'admin_geral', 'admin_local' ou 'aluno'
        "exp": datetime.utcnow() + timedelta(minutes=settings.JWT_EXPIRE_MINUTES),
        # "exp" = data/hora de expiração do token; calculada somando os minutos definidos no .env
    }

    # Assina e serializa o payload usando a chave secreta e o algoritmo HS256
    # Retorna o token como string (ex: "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...")
    return jwt.encode(payload, settings.JWT_SECRET, algorithm="HS256")


def decodificar_token(token: str) -> dict | None:
    """Valida e decodifica um token JWT. Retorna o payload como dicionário,
    ou None se o token for inválido ou estiver expirado."""

    try:
        # Tenta decodificar o token verificando a assinatura e a validade
        # algorithms=["HS256"] garante que só aceita tokens assinados com HS256
        return jwt.decode(token, settings.JWT_SECRET, algorithms=["HS256"])

    except JWTError:
        # Qualquer problema (token adulterado, expirado, malformado) cai aqui
        # Retorna None para indicar que o token não é válido
        return None
