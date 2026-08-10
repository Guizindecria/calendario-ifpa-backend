"""
routers/auth.py
---------------
Endpoints de autenticação. Esta camada só recebe a requisição, delega
para o serviço e devolve a resposta — nenhuma regra de negócio mora aqui.
"""

from typing import List

from fastapi import APIRouter, Depends

from app.core.permissoes import get_usuario_atual, so_admin
from app.schemas.auth import (
    CadastroInput,
    CadastroOutput,
    LoginInput,
    TokenOutput,
    UsuarioOutput,
)
from app.services import auth as servico

# prefix="/auth" faz todas as rotas abaixo começarem com /auth
# tags=["Auth"] agrupa as rotas na documentação automática (/docs)
router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/cadastro", response_model=CadastroOutput, status_code=201)
def cadastro(dados: CadastroInput):
    """Cria uma nova conta. Rota aberta — não exige token.

    status_code=201 ("Created") é a resposta correta para criação de recurso.
    """
    return servico.cadastrar_usuario(dados)


@router.post("/login", response_model=TokenOutput)
def login(dados: LoginInput):
    """Confere as credenciais e devolve o token JWT. Rota aberta."""
    return servico.autenticar_usuario(dados)


@router.get("/eu", response_model=UsuarioOutput)
def eu(usuario=Depends(get_usuario_atual)):
    """Devolve os dados da conta dona do token enviado.

    É a rota que comprova o ciclo completo: sem token válido no cabeçalho
    Authorization, o FastAPI responde 401 antes de chegar aqui.
    """
    return servico.buscar_usuario_por_id(usuario["id_usuario"])


@router.get("/usuarios", response_model=List[UsuarioOutput])
def usuarios(_=Depends(so_admin)):
    """Lista os usuários cadastrados.

    Restrita ao administrador geral: a versão anterior era aberta e
    expunha o nome e o e-mail de todos os cadastrados a qualquer visitante.
    """
    return servico.listar_usuarios()
