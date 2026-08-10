"""
validadores.py
--------------
Validações de formato que não são responsabilidade do banco.

Por que validar o CPF aqui, se o JavaScript já valida na tela?
Porque a validação do navegador pode ser desligada pelas ferramentas de
desenvolvedor (F12) ou simplesmente ignorada por quem chamar a API direto.
O navegador valida por conveniência; o servidor valida por segurança.
"""

import re


def apenas_digitos(valor: str) -> str:
    """Remove tudo que não for número. '529.982.247-25' vira '52998224725'."""
    return re.sub(r"\D", "", valor or "")


def cpf_valido(cpf_bruto: str) -> bool:
    """Confere os dois dígitos verificadores do CPF.

    Não basta ter 11 números: os dois últimos são calculados a partir dos
    nove primeiros. É isso que diferencia um CPF real de uma sequência
    qualquer digitada por engano.
    """
    cpf = apenas_digitos(cpf_bruto)

    # Precisa ter exatamente 11 dígitos
    if len(cpf) != 11:
        return False

    # Sequências como 111.111.111-11 passariam no cálculo,
    # mas não são CPFs válidos
    if cpf == cpf[0] * 11:
        return False

    def calcular_digito(base: str, peso_inicial: int) -> int:
        # Cada dígito é multiplicado por um peso decrescente e somado
        soma = sum(int(d) * (peso_inicial - i) for i, d in enumerate(base))
        resto = (soma * 10) % 11
        return 0 if resto == 10 else resto

    # Primeiro dígito verificador: calculado sobre os 9 primeiros números
    digito1 = calcular_digito(cpf[:9], 10)

    # Segundo dígito: calculado sobre os 9 primeiros + o dígito1
    digito2 = calcular_digito(cpf[:9] + str(digito1), 11)

    return cpf[9] == str(digito1) and cpf[10] == str(digito2)
