"""
banco.py
--------
Camada de acesso ao banco de dados.

Funciona em dois modos, definidos por settings.DB_ENGINE:
  - "mysql"  → produção (usa PyMySQL com TLS)
  - "sqlite" → testes locais (banco em arquivo, sem instalar nada)

Nenhum outro módulo escreve SQL. Assim, trocar de banco não exige
mexer na regra de negócio.
"""

import sqlite3

from app.core.config import settings

# Modo do banco ("mysql" ou "sqlite")
ENGINE = settings.DB_ENGINE.lower()

# O símbolo que marca um parâmetro muda conforme o driver:
#   sqlite usa "?"   |   PyMySQL usa "%s"
# Os valores NUNCA são concatenados na string da consulta — vão separados,
# o que impede injeção de SQL.
PH = "?" if ENGINE == "sqlite" else "%s"

# Colunas pelas quais é permitido pesquisar duplicidade.
# Lista fixa de propósito: nome de coluna não pode vir de fora.
COLUNAS_UNICAS = ("email", "nome_usuario", "cpf", "matricula")


def get_conexao():
    """Abre e devolve uma conexão com o banco, conforme o modo configurado."""
    if ENGINE == "sqlite":
        con = sqlite3.connect(settings.SQLITE_PATH)
        con.row_factory = sqlite3.Row  # permite acessar colunas pelo nome
        return con

    import ssl

    import pymysql

    # Serviços de banco em nuvem costumam exigir conexão criptografada.
    ssl_ctx = None
    if settings.DB_SSL:
        ssl_ctx = ssl.create_default_context()
        ssl_ctx.check_hostname = False
        ssl_ctx.verify_mode = ssl.CERT_NONE

    return pymysql.connect(
        host=settings.DB_HOST,
        port=settings.DB_PORT,
        user=settings.DB_USER,
        password=settings.DB_PASS,
        database=settings.DB_NAME,
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,  # devolve linhas como dicionário
        ssl=ssl_ctx,
        connect_timeout=10,
    )


def init_usuario():
    """Cria a tabela `usuario` caso não exista.

    ATENÇÃO: em produção quem manda é o script .sql da equipe de banco.
    Esta função existe apenas para permitir rodar o projeto localmente sem
    depender do servidor, e só roda quando CRIAR_TABELAS=True no .env.

    Motivo: se ela criasse a tabela num formato diferente do .sql oficial,
    o CREATE TABLE IF NOT EXISTS da equipe de banco não corrigiria nada
    depois — a tabela já existiria, errada. A estrutura abaixo é cópia
    fiel do .sql oficial.
    """
    con = get_conexao()
    cur = con.cursor()

    if ENGINE == "sqlite":
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS usuario (
                id_usuario   INTEGER PRIMARY KEY AUTOINCREMENT,
                nome_usuario VARCHAR(30)  NOT NULL UNIQUE,
                nome         VARCHAR(50)  NOT NULL,
                cpf          CHAR(11)     NOT NULL UNIQUE,
                matricula    VARCHAR(20)  NOT NULL UNIQUE,
                email        VARCHAR(100) NOT NULL UNIQUE,
                hash_senha   VARCHAR(255) NOT NULL,
                criado_em    DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
                tipo_perfil  TEXT         NOT NULL DEFAULT 'Comum'
            )
            """
        )
    else:
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS usuario (
                id_usuario   INT NOT NULL AUTO_INCREMENT,
                nome_usuario VARCHAR(30)  NOT NULL,
                nome         VARCHAR(50)  NOT NULL,
                cpf          CHAR(11)     NOT NULL,
                matricula    VARCHAR(20)  NOT NULL,
                email        VARCHAR(100) NOT NULL,
                hash_senha   VARCHAR(255) NOT NULL,
                criado_em    DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
                tipo_perfil  ENUM('Comum','Administrador Geral')
                             NOT NULL DEFAULT 'Comum',
                PRIMARY KEY (id_usuario),
                UNIQUE INDEX email_UNIQUE        (email ASC),
                UNIQUE INDEX nome_usuario_UNIQUE (nome_usuario ASC),
                UNIQUE INDEX cpf_UNIQUE          (cpf ASC),
                UNIQUE INDEX matricula_UNIQUE    (matricula ASC)
            ) ENGINE = InnoDB
            """
        )

    con.commit()
    cur.close()
    con.close()


def valor_existe(coluna: str, valor: str) -> bool:
    """Diz se já existe um usuário com esse valor na coluna informada.

    A coluna é conferida contra COLUNAS_UNICAS antes de entrar na consulta,
    para que nunca chegue ali um nome de coluna vindo de fora.
    """
    if coluna not in COLUNAS_UNICAS:
        raise ValueError(f"Coluna não permitida em consulta: {coluna}")

    con = get_conexao()
    cur = con.cursor()
    cur.execute(f"SELECT 1 FROM usuario WHERE {coluna} = {PH} LIMIT 1", (valor,))
    achou = cur.fetchone() is not None
    cur.close()
    con.close()
    return achou


def inserir_usuario(
    nome: str,
    nome_usuario: str,
    cpf: str,
    matricula: str,
    email: str,
    hash_senha: str,
    tipo_perfil: str = "Comum",
) -> int:
    """Insere um novo usuário e devolve o id gerado."""
    con = get_conexao()
    cur = con.cursor()
    cur.execute(
        f"INSERT INTO usuario "
        f"(nome_usuario, nome, cpf, matricula, email, hash_senha, tipo_perfil) "
        f"VALUES ({PH}, {PH}, {PH}, {PH}, {PH}, {PH}, {PH})",
        (nome_usuario, nome, cpf, matricula, email, hash_senha, tipo_perfil),
    )
    con.commit()
    novo_id = cur.lastrowid
    cur.close()
    con.close()
    return novo_id


def buscar_por_identificador(identificador: str, cpf_digitos: str):
    """Busca o usuário por QUALQUER um dos quatro identificadores de login.

    É isto que permite a mensagem "digite seu nome de usuário, e-mail, CPF
    ou matrícula": uma única consulta tenta os quatro, sem o usuário
    precisar informar qual está usando.

    `cpf_digitos` vem separado porque o CPF é guardado sem máscara — quem
    digita "529.982.247-25" precisa encontrar "52998224725".
    """
    con = get_conexao()
    cur = con.cursor()
    cur.execute(
        f"SELECT id_usuario, nome, nome_usuario, email, hash_senha, tipo_perfil "
        f"FROM usuario "
        f"WHERE email = {PH} OR nome_usuario = {PH} "
        f"   OR matricula = {PH} OR cpf = {PH} "
        f"LIMIT 1",
        (identificador, identificador, identificador, cpf_digitos),
    )
    linha = cur.fetchone()
    cur.close()
    con.close()
    return dict(linha) if linha is not None else None


def buscar_por_id(id_usuario: int):
    """Busca um usuário pelo id, sem a senha. Usado por GET /auth/eu."""
    con = get_conexao()
    cur = con.cursor()
    cur.execute(
        f"SELECT id_usuario, nome, nome_usuario, email, matricula, "
        f"tipo_perfil, criado_em "
        f"FROM usuario WHERE id_usuario = {PH}",
        (id_usuario,),
    )
    linha = cur.fetchone()
    cur.close()
    con.close()
    return dict(linha) if linha is not None else None


def listar_usuarios():
    """Lista todos os usuários — sem senha e sem CPF."""
    con = get_conexao()
    cur = con.cursor()
    cur.execute(
        "SELECT id_usuario, nome, nome_usuario, email, matricula, "
        "tipo_perfil, criado_em "
        "FROM usuario ORDER BY id_usuario"
    )
    linhas = cur.fetchall()
    cur.close()
    con.close()
    return [dict(linha) for linha in linhas]
