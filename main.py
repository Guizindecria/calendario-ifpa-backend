"""
main.py
-------
Ponto de entrada da API: cria a aplicação, configura o CORS e registra
as rotas de autenticação.
"""

# asynccontextmanager é usado para declarar o ciclo de vida da aplicação
from contextlib import asynccontextmanager

from fastapi import FastAPI

# CORS: autoriza o navegador a chamar esta API a partir de outro endereço
# (necessário porque o frontend é servido de um domínio diferente)
from fastapi.middleware.cors import CORSMiddleware

from app.core import banco
from app.core.config import settings
from app.routers.auth import router as auth_router


@asynccontextmanager
async def ciclo_de_vida(app: FastAPI):
    """Executa uma vez ao subir a API e uma vez ao encerrar.

    Substitui @app.on_event("startup"), que está depreciado no FastAPI atual.
    O código antes do `yield` roda na inicialização; o de depois, no desligamento.
    """
    if settings.CRIAR_TABELAS:
        # Só roda em desenvolvimento. Em produção a estrutura vem do .sql
        # da equipe de banco — ver comentário em config.CRIAR_TABELAS.
        try:
            banco.init_usuario()
            print("Tabela 'usuario' verificada/criada (modo desenvolvimento).")
        except Exception as erro:
            # A API sobe mesmo sem banco, para que /docs continue acessível
            # e o erro fique visível nos logs em vez de derrubar o serviço.
            print("AVISO: não foi possível criar a tabela:", erro)
    else:
        print("Criação automática de tabelas desligada (CRIAR_TABELAS=False).")

    yield  # a partir daqui a aplicação está no ar


app = FastAPI(
    title="Calendário Acadêmico IFPA — Autenticação",
    description="API de cadastro e login do Projeto Integrador.",
    version="1.0.0",
    lifespan=ciclo_de_vida,
)

# allow_origins=["*"] libera qualquer origem. É prático durante o
# desenvolvimento; antes da entrega final, troque pela URL exata do frontend.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,  # não usamos cookies: o token vai no cabeçalho
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", tags=["Status"])
def raiz():
    """Rota simples para verificar se a API está no ar."""
    return {"mensagem": "API de autenticação no ar. Acesse /docs para a documentação."}


# Registra as rotas de autenticação (/auth/cadastro, /auth/login, /auth/eu, /auth/usuarios)
app.include_router(auth_router)
