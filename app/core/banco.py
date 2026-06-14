"""
banco.py
--------
Camada de acesso ao banco de dados (repositório).

Funciona em dois modos, definidos por settings.DB_ENGINE:
  - "mysql"  → produção / Aiven (usa PyMySQL com TLS)
  - "sqlite" → apenas testes locais (banco em arquivo)

Os outros módulos NÃO falam SQL direto — eles chamam as funções daqui.
Assim, trocar de banco não exige mexer na lógica de negócio.
"""

import sqlite3
from app.core.config import settings

# Modo do banco ("mysql" ou "sqlite")
ENGINE = settings.DB_ENGINE.lower()

# Placeholder de parâmetros muda conforme o driver:
#   sqlite usa "?"   |   PyMySQL usa "%s"
PH = "?" if ENGINE == "sqlite" else "%s"


def get_conexao():
    """Abre e retorna uma conexão com o banco, conforme o modo configurado."""
    if ENGINE == "sqlite":
        con = sqlite3.connect(settings.SQLITE_PATH)
        con.row_factory = sqlite3.Row  # permite acessar colunas pelo nome
        return con

    # Modo MySQL (produção / Aiven)
    import pymysql
    import ssl

    # O Aiven exige conexão segura (TLS). Criamos um contexto SSL.
    # Não verificamos o certificado (CERT_NONE) para simplificar o deploy —
    # a conexão continua criptografada.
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
        cursorclass=pymysql.cursors.DictCursor,  # retorna linhas como dicionário
        ssl=ssl_ctx,
        connect_timeout=10,
    )


def init_usuario():
    """Cria a tabela `usuario` caso ela ainda não exista.
    Em produção o ideal é carregar o .sql completo, mas isto garante que o
    cadastro/login funcionem mesmo que só a tabela usuario exista."""
    con = get_conexao()
    cur = con.cursor()
    if ENGINE == "sqlite":
        cur.execute("""
            CREATE TABLE IF NOT EXISTS usuario (
                id_usuario   INTEGER PRIMARY KEY AUTOINCREMENT,
                nome_usuario TEXT NOT NULL,
                criado_em    TEXT DEFAULT CURRENT_TIMESTAMP,
                email        TEXT NOT NULL UNIQUE,
                hash_senha   TEXT NOT NULL,
                tipo_perfil  TEXT NOT NULL DEFAULT 'Comum'
            )
        """)
    else:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS usuario (
                id_usuario   INT NOT NULL AUTO_INCREMENT,
                nome_usuario VARCHAR(50) NOT NULL,
                criado_em    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                email        VARCHAR(100) NOT NULL,
                hash_senha   VARCHAR(255) NOT NULL,
                tipo_perfil  ENUM('Comum','Administrador Geral') NOT NULL DEFAULT 'Comum',
                PRIMARY KEY (id_usuario),
                UNIQUE INDEX email_UNIQUE (email ASC)
            ) ENGINE = InnoDB
        """)
    con.commit()
    cur.close()
    con.close()


def email_existe(email: str) -> bool:
    """Retorna True se já existir um usuário com esse e-mail."""
    con = get_conexao()
    cur = con.cursor()
    cur.execute(f"SELECT 1 FROM usuario WHERE email = {PH}", (email,))
    achou = cur.fetchone() is not None
    cur.close()
    con.close()
    return achou


def inserir_usuario(nome: str, email: str, hash_senha: str, tipo_perfil: str = "Comum") -> int:
    """Insere um novo usuário e retorna o id gerado."""
    con = get_conexao()
    cur = con.cursor()
    cur.execute(
        f"INSERT INTO usuario (nome_usuario, email, hash_senha, tipo_perfil) "
        f"VALUES ({PH}, {PH}, {PH}, {PH})",
        (nome, email, hash_senha, tipo_perfil),
    )
    con.commit()
    novo_id = cur.lastrowid
    cur.close()
    con.close()
    return novo_id


def buscar_por_email(email: str):
    """Busca um usuário pelo e-mail. Retorna um dicionário (ou None)."""
    con = get_conexao()
    cur = con.cursor()
    cur.execute(
        f"SELECT id_usuario, nome_usuario, email, hash_senha, tipo_perfil "
        f"FROM usuario WHERE email = {PH}",
        (email,),
    )
    linha = cur.fetchone()
    cur.close()
    con.close()
    return dict(linha) if linha is not None else None


def listar_usuarios():
    """Lista todos os usuários (SEM a senha) para visualização."""
    con = get_conexao()
    cur = con.cursor()
    cur.execute(
        "SELECT id_usuario, nome_usuario, email, tipo_perfil, criado_em "
        "FROM usuario ORDER BY id_usuario"
    )
    linhas = cur.fetchall()
    cur.close()
    con.close()
    return [dict(l) for l in linhas]
