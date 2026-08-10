"""
permissoes.py
-------------
Controle de acesso por perfil.

IMPORTANTE — correção feita nesta etapa:
os perfis aqui precisam ser EXATAMENTE os mesmos valores gravados na
coluna `usuario.tipo_perfil`, que é um ENUM('Comum','Administrador Geral').
A versão anterior comparava com 'admin_geral' / 'admin_local' / 'aluno',
nomes que nunca chegam a existir no banco — o efeito era que toda rota
protegida devolvia 403 mesmo para um usuário corretamente autenticado.
"""

# Depends = injeção de dependência do FastAPI; HTTPException = erro HTTP
from fastapi import Depends, HTTPException

# Esquema que lê o token do cabeçalho "Authorization: Bearer <token>"
from fastapi.security import OAuth2PasswordBearer

# Função que valida e decodifica o JWT
from app.core.seguranca import decodificar_token


# Valores válidos da coluna usuario.tipo_perfil
PERFIL_COMUM = "Comum"
PERFIL_ADMIN = "Administrador Geral"

# tokenUrl aponta para a rota que emite o token (usado pelo Swagger)
oauth2 = OAuth2PasswordBearer(tokenUrl="/auth/login")


def get_usuario_atual(token: str = Depends(oauth2)):
    """Lê o token da requisição e devolve os dados do usuário logado."""

    payload = decodificar_token(token)

    # decodificar_token devolve None quando o token é inválido ou expirou
    if not payload:
        raise HTTPException(status_code=401, detail="Token inválido ou expirado")

    # int(payload["sub"]) desfaz a conversão para string feita ao criar o token
    return {"id_usuario": int(payload["sub"]), "perfil": payload["perfil"]}


def requer_perfil(*perfis):
    """Fábrica de dependências: devolve uma dependência que só deixa passar
    usuários cujo perfil esteja na lista informada."""

    def dependencia(usuario=Depends(get_usuario_atual)):

        if usuario["perfil"] not in perfis:
            # 403 = autenticado, porém sem permissão para este recurso
            raise HTTPException(status_code=403, detail="Acesso negado")

        return usuario

    return dependencia


# Só o administrador geral
so_admin = requer_perfil(PERFIL_ADMIN)

# Qualquer usuário autenticado
qualquer_usuario = requer_perfil(PERFIL_COMUM, PERFIL_ADMIN)
