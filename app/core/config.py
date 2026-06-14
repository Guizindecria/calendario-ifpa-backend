# Importa BaseSettings do pydantic, que lê variáveis de ambiente automaticamente
from pydantic_settings import BaseSettings

# Define a classe de configurações do projeto
# Herdar de BaseSettings faz com que os valores sejam lidos do arquivo .env
class Settings(BaseSettings):

    # Qual banco usar: "mysql" (produção/Aiven) ou "sqlite" (apenas testes locais)
    DB_ENGINE: str = "mysql"

    # Caminho do arquivo SQLite (usado apenas quando DB_ENGINE = "sqlite")
    SQLITE_PATH: str = "local_teste.db"

    # Endereço do servidor MySQL (no Aiven, algo como nome-projeto.aivencloud.com)
    DB_HOST: str = "localhost"

    # Porta do MySQL (no Aiven costuma ser uma porta alta, ex: 12345; padrão local é 3306)
    DB_PORT: int = 3306

    # Liga a conexão segura (TLS). O Aiven EXIGE SSL, então deixe True em produção.
    DB_SSL: bool = True

    # Usuário do banco de dados
    DB_USER: str = "root"

    # Senha do banco de dados (deve ser preenchida no .env)
    DB_PASS: str = ""

    # Nome do banco de dados que será usado
    DB_NAME: str = "projeto_integrador"

    # Chave secreta para assinar os tokens JWT (DEVE ser trocada no .env)
    JWT_SECRET: str = ""

    # Tempo de validade do token JWT
    JWT_EXPIRE_MINUTES: int = 60

    # Servidor SMTP para envio de e-mails
    SMTP_HOST: str = ""

    # Porta do servidor SMTP
    SMTP_PORT: int = 587

    # E-mail usado para enviar as notificações
    SMTP_USER: str = ""

    # Senha de app do e-mail (no serviço do Gmail da Google é preciso gerar uma senha de app,
    # pois a Google nao permite usar senha normal para essa função)
    SMTP_PASS: str = ""

    #configura o comportamento do BaseSettings
    class Config:
        env_file = ".env"
settings = Settings()
