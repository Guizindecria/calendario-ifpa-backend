# Importa APIRouter (agrupa rotas por tema) e Depends (injeção de dependência do FastAPI)
from fastapi import APIRouter, Depends

# Importa Optional para parâmetros de query que podem ser omitidos
from typing import Optional

# Importa datetime para o parâmetro de filtro por prazo
from datetime import datetime

# Importa os schemas Pydantic que validam o corpo (body) das requisições
from app.schemas.schemas import (
    CadastroInput,      # body de POST /auth/cadastro
    LoginInput,         # body de POST /auth/login
    TurmaInput,         # body de POST /turmas/
    VinculoInput,       # body de POST /turmas/vincular
    EventoInput,        # body de POST /eventos/
    AulaInput,          # body de POST /aulas/
    SubstituicaoInput,  # body de POST /aulas/substituicao
)

# Importa as dependências de controle de acesso por perfil
from app.core.permissoes import so_admin_geral, admins, qualquer_usuario

# Importa o módulo de serviços — contém a lógica de negócio de cada operação
from app.services import services


# ═══════════════════════════════════════════════
# AUTH  /auth
# ═══════════════════════════════════════════════

# Cria o roteador de autenticação — todas as rotas aqui terão prefixo /auth
# tags=["Auth"] agrupa essas rotas na documentação do Swagger
auth_router = APIRouter(prefix="/auth", tags=["Auth"])

# Rota aberta (sem autenticação) para cadastro de novo usuário
# Recebe um JSON no formato CadastroInput e passa para o service
@auth_router.post("/cadastro")
def cadastro(dados: CadastroInput):
    return services.cadastrar_usuario(dados)  # chama o service que fará o INSERT no BD

# Rota aberta para login — retorna o token JWT se as credenciais forem válidas
@auth_router.post("/login")
def login(dados: LoginInput):
    return services.autenticar_usuario(dados)  # busca o usuário no BD e verifica a senha

# Rota para visualizar os usuários cadastrados (sem a senha)
# Útil para conferência/demonstração. Em produção, convém restringir a admins.
@auth_router.get("/usuarios")
def usuarios():
    return services.listar_usuarios()


# ═══════════════════════════════════════════════
# TURMAS  /turmas
# ═══════════════════════════════════════════════

# Cria o roteador de turmas — prefixo /turmas
turmas_router = APIRouter(prefix="/turmas", tags=["Turmas"])

# Rota para criar uma nova turma — restrita ao admin_geral
# Depends(so_admin_geral) valida o token JWT e exige perfil 'admin_geral'
@turmas_router.post("/")
def criar_turma(dados: TurmaInput, usuario=Depends(so_admin_geral)):
    return services.criar_turma(dados, usuario)  # gera código da turma e insere no BD

# Rota para vincular o usuário logado a uma turma via código
# qualquer_usuario = admin_geral, admin_local ou aluno
@turmas_router.post("/vincular")
def vincular(dados: VinculoInput, usuario=Depends(qualquer_usuario)):
    return services.vincular_aluno_turma(dados, usuario)  # insere em usuario_turma com perfil='aluno'

# Rota para listar turmas — o service filtra por perfil (admin_geral vê todas; aluno vê só as suas)
@turmas_router.get("/")
def listar_turmas(usuario=Depends(qualquer_usuario)):
    return services.listar_turmas(usuario)  # SELECT filtrado conforme o perfil do usuário


# ═══════════════════════════════════════════════
# EVENTOS  /eventos
# ═══════════════════════════════════════════════

# Cria o roteador de eventos — prefixo /eventos
eventos_router = APIRouter(prefix="/eventos", tags=["Eventos"])

# Rota para criar um evento — restrita a admins (admin_geral ou admin_local)
@eventos_router.post("/")
def criar_evento(dados: EventoInput, usuario=Depends(admins)):
    return services.criar_evento(dados, usuario)  # INSERT em evento (e atividade, se aplicável)

# Rota para listar todos os eventos de uma turma específica (pelo id da turma na URL)
# {id_turma} é um parâmetro de caminho (path parameter) convertido automaticamente para int
@eventos_router.get("/turma/{id_turma}")
def listar_eventos(id_turma: int, usuario=Depends(qualquer_usuario)):
    return services.listar_eventos_turma(id_turma, usuario)  # SELECT eventos da turma + institucionais

# Rota para filtrar eventos de uma turma com parâmetros opcionais de query
# Exemplo: GET /eventos/turma/3/filtrar?categoria=2&tipo=prova&prazo=2025-06-30T23:59:59
@eventos_router.get("/turma/{id_turma}/filtrar")
def filtrar_eventos(
    id_turma: int,                      # id da turma (path parameter)
    categoria: Optional[int] = None,    # filtra por id_categoria (query param opcional)
    tipo: Optional[str] = None,         # filtra por tipo_atividade (query param opcional)
    prazo: Optional[datetime] = None,   # filtra eventos com data_fim <= prazo (query param opcional)
    usuario=Depends(qualquer_usuario),  # valida o token e injeta os dados do usuário logado
):
    # Passa o usuário para o service poder validar se o aluno pertence à turma filtrada
    return services.filtrar_eventos(id_turma, categoria, tipo, prazo, usuario)


# ═══════════════════════════════════════════════
# AULAS  /aulas
# ═══════════════════════════════════════════════

# Cria o roteador de aulas — prefixo /aulas
aulas_router = APIRouter(prefix="/aulas", tags=["Aulas"])

# Rota para registrar uma aula no calendário da turma — restrita a admins
@aulas_router.post("/")
def registrar_aula(dados: AulaInput, usuario=Depends(admins)):
    return services.registrar_aula(dados, usuario)  # INSERT em item + dia_item

# Rota para registrar uma substituição de aula — restrita a admins
@aulas_router.post("/substituicao")
def registrar_substituicao(dados: SubstituicaoInput, usuario=Depends(admins)):
    return services.registrar_substituicao(dados, usuario)  # INSERT de novo item sem deletar o original


# ═══════════════════════════════════════════════
# NOTIFICAÇÕES  /notificacoes
# ═══════════════════════════════════════════════

# Cria o roteador de notificações — prefixo /notificacoes
notificacoes_router = APIRouter(prefix="/notificacoes", tags=["Notificações"])

# Rota para o usuário logado ver suas próprias notificações
# usuario["id_usuario"] é extraído do token JWT pela dependência qualquer_usuario
@notificacoes_router.get("/minhas")
def minhas_notificacoes(usuario=Depends(qualquer_usuario)):
    return services.listar_notificacoes_usuario(usuario["id_usuario"])  # SELECT em usuario_notificacao

# Rota para marcar uma notificação específica como lida
# {id_notificacao} identifica qual notificação será marcada (path parameter)
# O id do usuário é passado para garantir que só o dono pode marcar como lida
@notificacoes_router.patch("/{id_notificacao}/lida")
def marcar_lida(id_notificacao: int, usuario=Depends(qualquer_usuario)):
    return services.marcar_notificacao_lida(id_notificacao, usuario["id_usuario"])  # UPDATE foi_visto=1
