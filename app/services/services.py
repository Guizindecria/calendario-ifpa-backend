"""
services.py
-----------
Funções stub — a lógica real (queries SQL) será implementada pela equipe de BD.
Cada função indica claramente o que deve ser feito e quais tabelas estão envolvidas.
"""

# Importa as funções de segurança que serão usadas dentro dos services de autenticação
# hash_senha: transforma a senha em hash bcrypt antes de salvar
# verificar_senha: compara a senha digitada com o hash salvo no BD
# criar_token: gera o JWT após login bem-sucedido
from app.core.seguranca import hash_senha, verificar_senha, criar_token

# Camada de acesso ao banco (faz os INSERT/SELECT na tabela usuario)
from app.core import banco

# HTTPException para retornar erros HTTP corretos (401, 409, 422...)
from fastapi import HTTPException


# ═══════════════════════════════════════════════
# AUTH  (IMPLEMENTADO — tabela usuario)
# ═══════════════════════════════════════════════

def cadastrar_usuario(dados):
    """
    Tabela: usuario
    - Valida que senha == confirmar_senha
    - Verifica que o e-mail ainda não existe (é único)
    - Insere o usuário com a senha em hash (bcrypt) e perfil 'Comum'
    Mapeamento: dados.nome → nome_usuario | dados.email → email
                hash_senha(dados.senha) → hash_senha | 'Comum' → tipo_perfil
    """
    # 1. Senhas precisam ser iguais
    if dados.senha != dados.confirmar_senha:
        raise HTTPException(status_code=422, detail="As senhas não coincidem.")

    # 2. E-mail não pode estar cadastrado
    if banco.email_existe(dados.email):
        raise HTTPException(status_code=409, detail="Este e-mail já está cadastrado.")

    # 3. Insere o usuário (senha NUNCA é salva em texto puro)
    novo_id = banco.inserir_usuario(
        nome=dados.nome,
        email=dados.email,
        hash_senha=hash_senha(dados.senha),
        tipo_perfil="Comum",  # todo novo cadastro entra como usuário comum
    )

    return {"mensagem": "Usuário cadastrado com sucesso.", "id_usuario": novo_id}


def autenticar_usuario(dados):
    """
    Tabela: usuario
    - Busca o usuário pelo e-mail
    - Confere a senha com verificar_senha()
    - Retorna {token, perfil}
    """
    # 1. Busca o usuário pelo e-mail
    usuario = banco.buscar_por_email(dados.email)

    # 2/3. Se não existir OU a senha estiver errada → 401 (mensagem genérica por segurança)
    if usuario is None or not verificar_senha(dados.senha, usuario["hash_senha"]):
        raise HTTPException(status_code=401, detail="E-mail ou senha incorretos.")

    # 4. Gera o token JWT com o id e o perfil do usuário
    token = criar_token(usuario["id_usuario"], usuario["tipo_perfil"])

    return {"token": token, "perfil": usuario["tipo_perfil"]}


def listar_usuarios():
    """
    Tabela: usuario
    - Retorna todos os usuários cadastrados (SEM a senha), para visualização.
    """
    return banco.listar_usuarios()


# ═══════════════════════════════════════════════
# TURMAS
# ═══════════════════════════════════════════════

def criar_turma(dados, usuario):
    """
    Tabelas: turma
    - Gerar cod_turma único (uuid4[:8].upper())
    - INSERT em turma com cod gerado
    - Registrar log
    """
    # import uuid; cod = str(uuid.uuid4())[:8].upper()  → ex: "A3F9B2C1"
    # INSERT INTO turma (nome_turma, cod_turma, pode_entrar, id_ano_periodo)
    #   VALUES (dados.nome_turma, cod, 1, dados.id_ano_periodo)
    # pode_entrar=1 significa que a turma aceita novos alunos por padrão
    # Após o INSERT: registrar_log("criar_turma", usuario["id_usuario"], {"nome": dados.nome_turma})
    raise NotImplementedError("Equipe BD: implementar INSERT em turma")


def vincular_aluno_turma(dados, usuario):
    """
    Tabelas: turma, usuario_turma
    - Buscar turma pelo cod_turma
    - Verificar que pode_entrar == 1
    - INSERT em usuario_turma com perfil='aluno'
    """
    # 1. SELECT * FROM turma WHERE cod_turma = dados.cod_turma
    # 2. Se não encontrar → HTTPException 404 ("Turma não encontrada")
    # 3. Se turma.pode_entrar == 0 → HTTPException 403 ("Turma fechada para novos alunos")
    # 4. Verificar se o usuário já está vinculado (evitar duplicidade em usuario_turma)
    # 5. INSERT INTO usuario_turma (id_usuario, id_turma, perfil)
    #      VALUES (usuario["id_usuario"], turma.id_turma, 'aluno')
    raise NotImplementedError("Equipe BD: implementar vínculo usuario_turma")


def listar_turmas(usuario):
    """
    Tabelas: turma, usuario_turma
    - admin_geral: SELECT * FROM turma
    - outros: SELECT turmas vinculadas ao id_usuario
    """
    # Se usuario["perfil"] == "admin_geral":
    #   → SELECT * FROM turma  (vê todas as turmas do sistema)
    # Senão:
    #   → SELECT t.* FROM turma t
    #       JOIN usuario_turma ut ON ut.id_turma = t.id_turma
    #       WHERE ut.id_usuario = usuario["id_usuario"]
    raise NotImplementedError("Equipe BD: implementar SELECT em turma")


# ═══════════════════════════════════════════════
# EVENTOS
# ═══════════════════════════════════════════════

def criar_evento(dados, usuario):
    """
    Tabelas: evento, atividade
    Colunas evento (v8): titulo, desc_evento, natureza, data_inicio, data_fim,
                         data_criacao, id_usuario, id_categoria, turma_id_turma
    - Validar: se dados.natureza == 'local', dados.id_turma é obrigatório
    - INSERT em evento:
        titulo         = dados.titulo
        desc_evento    = dados.desc_evento          (nullable)
        natureza       = dados.natureza
        data_inicio    = dados.data_inicio
        data_fim       = dados.data_fim
        id_usuario     = usuario["id_usuario"]
        id_categoria   = dados.id_categoria
        turma_id_turma = dados.id_turma             (NULL para natureza='institucional')
    - Se dados.tipo_atividade informado:
        INSERT em atividade (id_evento=<novo_id>, tipo_atividade=dados.tipo_atividade, status='pendente')
    - Chamar agendar_notificacao(id_evento=<novo_id>, dados=dados) após commit
    - Registrar log
    """
    # Validação de negócio antes do INSERT:
    #   if dados.natureza == 'local' and dados.id_turma is None → HTTPException 422
    # Após o INSERT em evento, recuperar o id gerado (cursor.lastrowid ou RETURNING id_evento)
    # Se dados.tipo_atividade não for None:
    #   INSERT INTO atividade (id_evento, tipo_atividade, status)
    #     VALUES (<novo_id>, dados.tipo_atividade, 'pendente')
    # Chamar agendar_notificacao para notificar os alunos afetados
    # Chamar registrar_log para auditoria
    raise NotImplementedError("Equipe BD: implementar INSERT em evento")


def listar_eventos_turma(id_turma, usuario):
    """
    Tabelas: evento, item, dia_item, dia, calendario_academico
    - Retornar eventos da turma + eventos institucionais (natureza='institucional')
    - Aluno só vê própria turma (RF14)
    """
    # SELECT e.* FROM evento e
    # WHERE e.turma_id_turma = id_turma      -- eventos da turma específica
    #    OR e.natureza = 'institucional'      -- eventos que valem para toda a escola
    # Se usuario["perfil"] == "aluno": validar que id_turma pertence ao próprio usuário
    #   (verificar em usuario_turma antes de executar o SELECT)
    raise NotImplementedError("Equipe BD: implementar SELECT com JOIN")


def filtrar_eventos(id_turma, categoria=None, tipo=None, prazo=None, usuario=None):
    """
    Tabelas: evento, atividade
    - Validar acesso: aluno só pode filtrar sua própria turma (usuario["id_usuario"] em usuario_turma)
    - SELECT em evento WHERE turma_id_turma = id_turma (ou natureza='institucional')
    - Aplicar filtros opcionais:
        categoria    → WHERE id_categoria = categoria
        tipo         → JOIN atividade WHERE tipo_atividade = tipo
        prazo        → WHERE data_fim <= prazo
    """
    # Montar a query dinamicamente adicionando cláusulas WHERE conforme os parâmetros fornecidos:
    #   query = "SELECT * FROM evento WHERE (turma_id_turma = %s OR natureza = 'institucional')"
    #   params = [id_turma]
    #   if categoria: query += " AND id_categoria = %s"; params.append(categoria)
    #   if tipo: query += " JOIN atividade ... AND tipo_atividade = %s"; params.append(tipo)
    #   if prazo: query += " AND data_fim <= %s"; params.append(prazo)
    raise NotImplementedError("Equipe BD: implementar SELECT com filtros dinâmicos")


# ═══════════════════════════════════════════════
# AULAS
# ═══════════════════════════════════════════════

def registrar_aula(dados, usuario):
    """
    Tabelas: item, disciplina, dia_item
    Nota v8: disciplina.nome_disciplina foi removido — o nome da disciplina
             agora é evento.titulo do evento referenciado por dados.id_evento.
    - INSERT em item (id_evento, horario_inicio, horario_fim)
    - Verificar que existe registro em disciplina com id_evento=dados.id_evento
      (garante que o evento é do tipo disciplina)
    - INSERT em dia_item (id_dia=dados.id_dia, id_item=<novo_id>)
    - Registrar log
    """
    # 1. SELECT 1 FROM disciplina WHERE id_evento = dados.id_evento
    #    → Se não existir: HTTPException 422 ("Evento não é uma disciplina")
    # 2. INSERT INTO item (id_evento, horario_inicio, horario_fim)
    #      VALUES (dados.id_evento, dados.horario_inicio, dados.horario_fim)
    # 3. id_novo_item = cursor.lastrowid
    # 4. INSERT INTO dia_item (id_dia, id_item)
    #      VALUES (dados.id_dia, id_novo_item)
    # 5. registrar_log("registrar_aula", usuario["id_usuario"], {"id_dia": dados.id_dia, ...})
    raise NotImplementedError("Equipe BD: implementar INSERT em item + dia_item")


def registrar_substituicao(dados, usuario):
    """
    Tabelas: item, dia_item
    - Manter item original intacto (NÃO deletar)
    - INSERT novo item com disciplina substituta
    - Registrar log com justificativa
    """
    # IMPORTANTE: não deletar nem alterar o item original (preserva histórico e auditoria)
    # 1. Verificar que dados.id_item_original existe em item
    # 2. Verificar que dados.id_evento_substituto existe em disciplina
    # 3. INSERT INTO item (id_evento, horario_inicio, horario_fim)
    #      usando os mesmos horários do item original (buscar no BD)
    # 4. INSERT INTO dia_item (id_dia=dados.id_dia, id_item=<novo_id>)
    # 5. registrar_log("substituicao", usuario["id_usuario"],
    #      {"original": dados.id_item_original, "substituto": dados.id_evento_substituto,
    #       "justificativa": dados.justificativa})
    raise NotImplementedError("Equipe BD: implementar substituição preservando original")


# ═══════════════════════════════════════════════
# NOTIFICAÇÕES
# ═══════════════════════════════════════════════

def agendar_notificacao(id_evento, dados):
    """
    Tabelas: notificacao, usuario_notificacao, usuario_turma
    Colunas notificacao (v8): nome_notificacao, desc_notificacao (NOT NULL),
                              data_criacao, tipo, evento_id_evento
    - INSERT em notificacao:
        nome_notificacao  = dados.titulo
        desc_notificacao  = dados.desc_evento ou "" (NOT NULL no v8 — nunca enviar NULL)
        tipo              = 'evento'
        evento_id_evento  = id_evento
    - Buscar todos os alunos da turma via usuario_turma WHERE id_turma = dados.id_turma
      (para eventos institucionais: buscar alunos de todas as turmas)
    - Para cada aluno: checar duplicidade em usuario_notificacao, depois INSERT
    - Chamar enviar_email() para cada destinatário
    """
    # 1. INSERT INTO notificacao (nome_notificacao, desc_notificacao, tipo, evento_id_evento)
    #      VALUES (dados.titulo, dados.desc_evento or "", 'evento', id_evento)
    # 2. id_notif = cursor.lastrowid
    # 3. Se dados.natureza == 'local':
    #      destinatarios = SELECT id_usuario FROM usuario_turma WHERE id_turma = dados.id_turma
    #    Senão (institucional):
    #      destinatarios = SELECT DISTINCT id_usuario FROM usuario_turma
    # 4. Para cada aluno em destinatarios:
    #      já_existe = SELECT 1 FROM usuario_notificacao
    #                  WHERE usuario_id_usuario = aluno AND notificacao_id_notificacao = id_notif
    #      Se não existe: INSERT INTO usuario_notificacao (...) VALUES (aluno, id_notif, 0, NULL)
    #      enviar_email(aluno.login, "Novo evento: " + dados.titulo, dados.desc_evento or "")
    raise NotImplementedError("Equipe BD: implementar INSERT + deduplicação")


def listar_notificacoes_usuario(id_usuario):
    """
    Tabelas: notificacao, usuario_notificacao
    - SELECT notificações do usuário ordenadas por data_criacao DESC
    """
    # SELECT n.*, un.foi_visto, un.visto_em
    # FROM notificacao n
    # JOIN usuario_notificacao un ON un.notificacao_id_notificacao = n.id_notificacao
    # WHERE un.usuario_id_usuario = id_usuario
    # ORDER BY n.data_criacao DESC
    raise NotImplementedError("Equipe BD: implementar SELECT com JOIN")


def marcar_notificacao_lida(id_notificacao, id_usuario):
    """
    Tabelas: usuario_notificacao
    - UPDATE foi_visto=1, visto_em=NOW()
    """
    # UPDATE usuario_notificacao
    # SET foi_visto = 1, visto_em = NOW()
    # WHERE notificacao_id_notificacao = id_notificacao
    #   AND usuario_id_usuario = id_usuario
    # Verificar que a linha existe antes de atualizar — se não existir: HTTPException 404
    raise NotImplementedError("Equipe BD: implementar UPDATE em usuario_notificacao")


# ═══════════════════════════════════════════════
# LOG
# ═══════════════════════════════════════════════

def registrar_log(acao: str, id_usuario: int, payload: dict):
    """
    Tabelas: log_alteracao
    - INSERT em log_alteracao com JSON {acao, ...payload}
    - Chamado internamente pelos outros services após toda alteração
    """
    # import json
    # log_json = json.dumps({"acao": acao, **payload})  → serializa o dicionário em JSON
    # INSERT INTO log_alteracao (id_usuario, log)
    #   VALUES (id_usuario, log_json)
    # data_alteracao é preenchida automaticamente pelo DEFAULT CURRENT_TIMESTAMP do BD
    raise NotImplementedError("Equipe BD: implementar INSERT em log_alteracao")


# ═══════════════════════════════════════════════
# EMAIL
# ═══════════════════════════════════════════════

def enviar_email(destinatario: str, assunto: str, corpo: str):
    """
    Sem BD — usa SMTP do .env
    - Enviar e-mail via smtplib com starttls
    - Chamado por agendar_notificacao()
    """
    # import smtplib
    # from email.mime.text import MIMEText
    # msg = MIMEText(corpo)              → monta o corpo do e-mail
    # msg["Subject"] = assunto           → define o assunto
    # msg["From"] = settings.SMTP_USER   → remetente (do .env)
    # msg["To"] = destinatario           → e-mail do aluno
    # with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as smtp:
    #     smtp.starttls()                → inicia a criptografia TLS
    #     smtp.login(settings.SMTP_USER, settings.SMTP_PASS)  → autentica com o e-mail do .env
    #     smtp.send_message(msg)         → envia o e-mail
    raise NotImplementedError("Implementar envio SMTP")
