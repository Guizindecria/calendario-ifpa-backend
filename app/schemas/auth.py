"""
schemas/auth.py
---------------
Contratos de dados (Pydantic) das rotas de autenticação.

Primeira barreira do backend: se o JSON recebido não obedecer ao formato
declarado aqui, o FastAPI devolve 422 e a função da rota nem executa.
Os limites de tamanho são os mesmos das colunas do banco, para que um
valor grande demais seja recusado com mensagem clara em vez de estourar
no INSERT.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field, field_validator

from app.core.validadores import apenas_digitos, cpf_valido


class CadastroInput(BaseModel):
    """Corpo de POST /auth/cadastro."""

    # → coluna `nome` VARCHAR(50): nome da pessoa, aceita espaço e acento
    nome: str = Field(min_length=2, max_length=50)

    # → coluna `nome_usuario` VARCHAR(30): é o LOGIN, precisa ser único
    nome_usuario: str = Field(min_length=3, max_length=30)

    # → coluna `cpf` CHAR(11): guardado sem máscara
    cpf: str = Field(max_length=14)  # aceita 14 com máscara; é limpo abaixo

    # → coluna `matricula` VARCHAR(20)
    matricula: str = Field(min_length=4, max_length=20)

    # → coluna `email` VARCHAR(100)
    email: EmailStr = Field(max_length=100)

    # max_length=72: o bcrypt trabalha com no máximo 72 bytes
    senha: str = Field(min_length=8, max_length=72)

    confirmar_senha: str

    @field_validator("nome_usuario")
    @classmethod
    def validar_nome_usuario(cls, valor: str) -> str:
        """Login não pode ter espaço nem símbolo — só letras, números, ponto
        e sublinhado. Facilita digitar e evita confusão entre parecidos."""
        valor = valor.strip()
        permitido = all(c.isascii() and (c.isalnum() or c in "._") for c in valor)
        if not permitido:
            raise ValueError(
                "Nome de usuário deve conter apenas letras, números, ponto ou _"
            )
        return valor.lower()

    @field_validator("cpf")
    @classmethod
    def validar_cpf(cls, valor: str) -> str:
        """Confere os dígitos verificadores e devolve só os 11 números.

        Guardar sem máscara evita que o mesmo CPF entre duas vezes escrito
        de formas diferentes ('529.982.247-25' e '52998224725')."""
        if not cpf_valido(valor):
            raise ValueError("CPF inválido")
        return apenas_digitos(valor)

    @field_validator("matricula")
    @classmethod
    def validar_matricula(cls, valor: str) -> str:
        """Matrícula é composta apenas por números."""
        valor = valor.strip()
        if not valor.isdigit():
            raise ValueError("Matrícula deve conter apenas números")
        return valor


class LoginInput(BaseModel):
    """Corpo de POST /auth/login.

    Um campo só: a pessoa digita o que preferir (nome de usuário, e-mail,
    CPF ou matrícula) e o servidor descobre qual é.
    """

    identificador: str = Field(min_length=3, max_length=100)
    senha: str = Field(max_length=72)


class TokenOutput(BaseModel):
    """Resposta de POST /auth/login."""

    token: str   # JWT para o cabeçalho Authorization das próximas chamadas
    perfil: str  # 'Comum' ou 'Administrador Geral'
    nome: str    # usado pela tela na mensagem de boas-vindas


class UsuarioOutput(BaseModel):
    """Representação pública de um usuário.

    Não inclui senha nem CPF: o CPF é dado pessoal e não há motivo para
    trafegar em uma listagem.
    """

    id_usuario: int
    nome: str
    nome_usuario: str
    email: EmailStr
    matricula: str
    tipo_perfil: str
    criado_em: Optional[datetime] = None


class CadastroOutput(BaseModel):
    """Resposta de POST /auth/cadastro."""

    mensagem: str
    id_usuario: int
