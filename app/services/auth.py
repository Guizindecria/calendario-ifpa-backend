"""
services/auth.py
----------------
Regra de negócio da autenticação.

Camada entre as rotas e o banco: as rotas não sabem SQL e o banco não sabe
o que é um token. Toda decisão ("as senhas conferem?", "esse CPF já
existe?") acontece aqui.
"""

from fastapi import HTTPException

from app.core import banco
from app.core.permissoes import PERFIL_COMUM
from app.core.seguranca import criar_token, hash_senha, verificar_senha
from app.core.validadores import apenas_digitos


def cadastrar_usuario(dados):
    """Cadastra um novo usuário.

    Observação importante sobre o mapeamento das colunas:
        dados.nome         → coluna `nome`         (nome da pessoa)
        dados.nome_usuario → coluna `nome_usuario` (login)
    A versão anterior gravava o nome da pessoa dentro de `nome_usuario`,
    que é o campo de login. Quem se cadastrou antes desta correção tem os
    dados trocados no banco.
    """

    # 1. As duas senhas precisam ser iguais.
    #    422 = requisição bem formada, mas o conteúdo não faz sentido.
    if dados.senha != dados.confirmar_senha:
        raise HTTPException(status_code=422, detail="As senhas não coincidem.")

    # E-mail em minúsculas: "Aluno@ifpa.edu.br" e "aluno@ifpa.edu.br" são a
    # mesma conta. Sem isso, a restrição UNIQUE do banco deixaria as duas
    # passarem como cadastros diferentes.
    email = dados.email.strip().lower()

    # 2. Confere cada campo único separadamente, para dizer exatamente qual
    #    está repetido. Uma mensagem genérica ("dados já cadastrados")
    #    deixaria a pessoa sem saber o que corrigir.
    #    409 = conflito com algo que já existe.
    duplicados = [
        ("email", email, "Este e-mail já está cadastrado."),
        ("nome_usuario", dados.nome_usuario, "Este nome de usuário já está em uso."),
        ("cpf", dados.cpf, "Este CPF já está cadastrado."),
        ("matricula", dados.matricula, "Esta matrícula já está cadastrada."),
    ]
    for coluna, valor, mensagem in duplicados:
        if banco.valor_existe(coluna, valor):
            raise HTTPException(status_code=409, detail=mensagem)

    # 3. Insere. A senha em texto puro nunca chega ao banco: só o hash.
    #    O CPF já chegou sem máscara, limpo pelo schema.
    novo_id = banco.inserir_usuario(
        nome=dados.nome.strip(),
        nome_usuario=dados.nome_usuario,
        cpf=dados.cpf,
        matricula=dados.matricula,
        email=email,
        hash_senha=hash_senha(dados.senha),
        tipo_perfil=PERFIL_COMUM,  # todo cadastro novo entra como comum
    )

    return {"mensagem": "Usuário cadastrado com sucesso.", "id_usuario": novo_id}


def autenticar_usuario(dados):
    """Confere as credenciais e devolve o token JWT.

    Aceita os quatro identificadores sem que a pessoa precise dizer qual
    está usando — é o que sustenta a mensagem da tela: "digite seu nome de
    usuário, e-mail, CPF ou matrícula".
    """

    identificador = dados.identificador.strip().lower()

    # O CPF é guardado sem máscara. Se a pessoa digitou "529.982.247-25",
    # o que precisa ir para a consulta é "52998224725".
    cpf_digitos = apenas_digitos(identificador)

    usuario = banco.buscar_por_identificador(identificador, cpf_digitos)

    # Mensagem propositalmente igual nos dois casos (não existe / senha
    # errada). Se fossem diferentes, daria para descobrir quais e-mails e
    # matrículas estão cadastrados só observando a resposta.
    if usuario is None or not verificar_senha(dados.senha, usuario["hash_senha"]):
        raise HTTPException(status_code=401, detail="Credenciais incorretas.")

    token = criar_token(usuario["id_usuario"], usuario["tipo_perfil"])

    return {
        "token": token,
        "perfil": usuario["tipo_perfil"],
        "nome": usuario["nome"],
    }


def listar_usuarios():
    """Lista os usuários cadastrados, sem senha e sem CPF."""
    return banco.listar_usuarios()


def buscar_usuario_por_id(id_usuario: int):
    """Devolve os dados do dono do token — usado por GET /auth/eu."""

    usuario = banco.buscar_por_id(id_usuario)

    # Token válido, mas o usuário foi removido depois de o token ser emitido
    if usuario is None:
        raise HTTPException(status_code=404, detail="Usuário não encontrado.")

    return usuario
