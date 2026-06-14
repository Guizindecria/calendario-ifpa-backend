# Importa a classe FastAPI, que é o framework usado para criar a API
from fastapi import FastAPI

# Importa o middleware de CORS, que libera o navegador a chamar a API de outro domínio
# (necessário para o frontend hospedado conseguir falar com o backend)
from fastapi.middleware.cors import CORSMiddleware

# Camada de banco — usada para criar a tabela usuario na inicialização
from app.core import banco

# Importa os roteadores de cada módulo da aplicação
# Cada roteador agrupa as rotas de um tema (auth, turmas, eventos, etc.)
from app.routers.routers import (
    auth_router,          # rotas de autenticação: /auth/cadastro, /auth/login
    turmas_router,        # rotas de turmas: /turmas/
    eventos_router,       # rotas de eventos: /eventos/
    aulas_router,         # rotas de aulas: /aulas/
    notificacoes_router,  # rotas de notificações: /notificacoes/
)

# Cria a instância principal da aplicação FastAPI
# O título aparece na documentação automática em /docs
app = FastAPI(title="Calendário Acadêmico IFPA")

# Libera o acesso à API a partir de qualquer origem (frontend hospedado, etc.)
# Em produção real, troque allow_origins=["*"] pela URL exata do seu frontend.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],      # quais sites podem chamar a API ("*" = todos)
    allow_credentials=False,  # não usamos cookies (o token vai no corpo/cabeçalho)
    allow_methods=["*"],      # quais métodos HTTP são permitidos (GET, POST, etc.)
    allow_headers=["*"],      # quais cabeçalhos são permitidos
)


# Ao iniciar a API, garante que a tabela `usuario` existe.
# Se o banco não estiver acessível, a API ainda sobe (apenas registra um aviso),
# para que /docs continue funcionando.
@app.on_event("startup")
def inicializar_banco():
    try:
        banco.init_usuario()
        print("Tabela 'usuario' verificada/criada com sucesso.")
    except Exception as erro:
        print("AVISO: não foi possível inicializar o banco:", erro)


# Rota raiz simples — útil para checar rapidamente se a API está no ar
@app.get("/")
def raiz():
    return {"mensagem": "API do Calendário Acadêmico IFPA no ar. Acesse /docs para a documentação."}

# Registra o roteador de autenticação na aplicação
# Todas as rotas definidas em auth_router ficam disponíveis com o prefixo /auth
app.include_router(auth_router)

# Registra o roteador de turmas — prefixo /turmas
app.include_router(turmas_router)

# Registra o roteador de eventos — prefixo /eventos
app.include_router(eventos_router)

# Registra o roteador de aulas — prefixo /aulas
app.include_router(aulas_router)

# Registra o roteador de notificações — prefixo /notificacoes
app.include_router(notificacoes_router)
