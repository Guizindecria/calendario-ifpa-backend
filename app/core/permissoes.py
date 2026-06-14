# Importa Depends (injeção de dependência do FastAPI) e HTTPException (para lançar erros HTTP)
from fastapi import Depends, HTTPException

# Importa o esquema OAuth2 com fluxo de senha
from fastapi.security import OAuth2PasswordBearer

# Importa a função que lê e valida o token JWT
from app.core.seguranca import decodificar_token

# Cria o esquema de autenticação OAuth2
# tokenUrl="/auth/login"
oauth2 = OAuth2PasswordBearer(tokenUrl="/auth/login")


def get_usuario_atual(token: str = Depends(oauth2)):
    # Tenta decodificar o token recebido no header da requisição
    payload = decodificar_token(token)

    # Se o token for inválido ou expirado, decodificar_token retorna None
    if not payload:
        # Lança erro 401 Unauthorized — o cliente precisa fazer login novamente
        raise HTTPException(status_code=401, detail="Token inválido ou expirado")

    # Retorna um dicionário com os dados do usuário extraídos do payload do token
    # int(payload["sub"]) converte o id de volta para inteiro (foi salvo como string no token)
    return {"id_usuario": int(payload["sub"]), "perfil": payload["perfil"]}


def requer_perfil(*perfis):
    # Função interna que será usada como dependência pelo FastAPI
    # Chama get_usuario_atual primeiro para garantir que o token é válido
    def dependencia(usuario=Depends(get_usuario_atual)):

        # Verifica se o perfil do usuário está na lista de perfis permitidos para a rota
        if usuario["perfil"] not in perfis:
            # Lança erro 403 Forbidden — autenticado mas sem permissão para esse recurso
            raise HTTPException(status_code=403, detail="Acesso negado")

        # Perfil autorizado: retorna o usuário para ser injetado na função da rota
        return usuario

    # Retorna a função de dependência configurada com os perfis recebidos
    return dependencia

# Permite acesso apenas ao administrador geral do sistema
so_admin_geral   = requer_perfil("admin_geral")

# Permite acesso ao admin geral e ao admin local (ex: coordenador de turma)
admins           = requer_perfil("admin_geral", "admin_local")

# Permite acesso a qualquer usuário autenticado (admin geral, admin local ou aluno)
qualquer_usuario = requer_perfil("admin_geral", "admin_local", "aluno")
