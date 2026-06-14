# Importa BaseModel (base para todos os schemas) e EmailStr (valida formato de e-mail automaticamente)
from pydantic import BaseModel, EmailStr

# Importa datetime para campos de data/hora
from datetime import datetime

# Importa Optional para campos que não são obrigatórios (podem ser None)
from typing import Optional


# ─── Auth ─────────────────────────────────────────────────────────────────────

# Schema de entrada para o cadastro de novo usuário
# (alinhado à tabela `usuario` do banco: nome_usuario, email, hash_senha, tipo_perfil)
class CadastroInput(BaseModel):
    nome: str            # → usuario.nome_usuario
    email: EmailStr      # → usuario.email (validado pelo Pydantic; é único no banco)
    senha: str           # Senha em texto puro — será transformada em hash antes de salvar
    confirmar_senha: str # Repetição da senha — o service valida se é igual a `senha`


# Schema de entrada para o login
class LoginInput(BaseModel):
    email: EmailStr  # E-mail do usuário (identificador único)
    senha: str       # Senha em texto puro — será comparada ao hash armazenado no BD


# Schema de saída após login bem-sucedido
class TokenOutput(BaseModel):
    token: str   # Token JWT gerado — deve ser enviado no header Authorization das próximas requisições
    perfil: str  # Perfil do usuário: 'Comum' ou 'Administrador Geral'


# Schema de saída para listar usuários (NUNCA inclui a senha/hash)
class UsuarioOutput(BaseModel):
    id_usuario: int
    nome_usuario: str
    email: EmailStr
    tipo_perfil: str
    criado_em: Optional[datetime] = None


# ─── Turma ────────────────────────────────────────────────────────────────────

# Schema de entrada para criação de uma nova turma (uso exclusivo do admin_geral)
class TurmaInput(BaseModel):
    nome_turma: str      # Nome da turma (ex: "Informática 2025.1")
    id_ano_periodo: int  # FK para a tabela ano_periodo — define o ano/semestre letivo da turma


# Schema de entrada para um aluno se vincular a uma turma usando o código dela
class VinculoInput(BaseModel):
    cod_turma: str  # Código único da turma (gerado no cadastro, ex: "A3F9B2C1")


# ─── Evento ───────────────────────────────────────────────────────────────────

# Schema de entrada para criação de um evento no calendário
class EventoInput(BaseModel):
    natureza: str                      # Tipo do evento: 'institucional' (toda a escola) ou 'local' (só a turma)
    titulo: str                        # → evento.titulo (NOT NULL) — nome do evento exibido no calendário
    desc_evento: Optional[str] = None  # → evento.desc_evento (nullable) — descrição detalhada do evento
    data_inicio: datetime              # Data e hora de início do evento
    data_fim: datetime                 # Data e hora de término do evento
    id_categoria: int                  # FK para a tabela categoria — classifica o tipo de evento (prova, feriado, etc.)
    id_turma: Optional[int] = None     # → evento.turma_id_turma; obrigatório se natureza == 'local', ignorado se 'institucional'
    tipo_atividade: Optional[str] = None  # Se informado, cria também um registro na tabela atividade (ex: 'prova', 'trabalho')


# ─── Aula ─────────────────────────────────────────────────────────────────────
# Nota v8: disciplina.nome_disciplina foi removido — o nome da disciplina
# agora vive em evento.titulo do evento vinculado ao item.

# Schema de entrada para registrar uma aula no calendário da turma
class AulaInput(BaseModel):
    id_dia: int          # FK para a tabela dia — indica em qual dia do calendário a aula será inserida
    id_evento: int       # FK para evento — o evento cujo titulo é o nome da disciplina (ex: "Matemática")
    horario_inicio: str  # Horário de início da aula no formato "HH:MM" (ex: "07:30")
    horario_fim: str     # Horário de término da aula no formato "HH:MM" (ex: "09:10")


# Schema de entrada para registrar uma substituição de aula
class SubstituicaoInput(BaseModel):
    id_dia: int                        # FK para dia — dia em que ocorre a substituição
    id_item_original: int              # FK para item — aula original que será substituída (NÃO é deletada)
    id_evento_substituto: int          # FK para evento — disciplina/evento que ocupará o horário no lugar
    justificativa: Optional[str] = None  # Motivo da substituição — salvo no log de alterações
