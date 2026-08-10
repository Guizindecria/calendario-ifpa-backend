"""
config.py
---------
Configurações da aplicação, lidas do arquivo .env.

Herdar de BaseSettings faz o Pydantic ler cada atributo abaixo de uma
variável de ambiente com o mesmo nome. Assim nenhuma senha ou chave
secreta fica escrita no código-fonte enviado ao GitHub.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    # ─── Banco de dados ───────────────────────────────────────────────

    # Qual banco usar: "mysql" (produção) ou "sqlite" (testes locais)
    DB_ENGINE: str = "sqlite"

    # Caminho do arquivo SQLite (usado apenas quando DB_ENGINE = "sqlite")
    SQLITE_PATH: str = "local_teste.db"

    # Endereço do servidor MySQL
    DB_HOST: str = "localhost"

    # Porta do MySQL (padrão local é 3306)
    DB_PORT: int = 3306

    # Liga a conexão segura (TLS). Serviços em nuvem costumam exigir.
    DB_SSL: bool = True

    # Usuário do banco de dados
    DB_USER: str = "root"

    # Senha do banco de dados (preenchida no .env)
    DB_PASS: str = ""

    # Nome do banco de dados
    DB_NAME: str = "projeto_integrador"

    # ─── Autenticação ─────────────────────────────────────────────────

    # Chave secreta que assina os tokens JWT.
    # NÃO tem valor padrão de propósito: se faltar no .env, a aplicação
    # falha ao iniciar em vez de assinar tokens com uma chave vazia
    # (que qualquer pessoa conseguiria falsificar).
    JWT_SECRET: str

    # Tempo de validade do token, em minutos
    JWT_EXPIRE_MINUTES: int = 60

    # ─── Criação de tabelas ───────────────────────────────────────────

    # Se True, a API cria a tabela `usuario` ao iniciar, caso não exista.
    #
    # Padrão False de propósito. Em produção quem define a estrutura é o
    # script .sql da equipe de banco de dados. Se a API criasse a tabela
    # num formato ligeiramente diferente, o CREATE TABLE IF NOT EXISTS
    # daquele script não corrigiria nada depois — a tabela já existiria,
    # errada, e ninguém perceberia até um campo parar de gravar.
    #
    # Deixe True apenas no seu .env local, para desenvolver sem depender
    # do servidor de banco.
    CRIAR_TABELAS: bool = False

    # Configura o comportamento do BaseSettings (estilo Pydantic v2)
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


# Instância única usada por toda a aplicação
settings = Settings()
