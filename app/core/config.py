# Importa BaseSettings do pydantic, que lê variáveis de ambiente automaticamente
from pydantic_settings import BaseSettings

# Define a classe de configurações do projeto
# Herdar de BaseSettings faz com que os valores sejam lidos do arquivo .env
class Settings(BaseSettings):

    # Endereço do servidor MySQL
    DB_HOST: str = "[IP_ADDRESS]/localhost"

    # Usuário do banco de dados
    DB_USER: str = "root"

    # Senha do banco de dados (deve ser preenchida no .env)
    DB_PASS: str = ""

    # Nome do banco de dados que será usado
    DB_NAME: str = "calendario_academico"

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
