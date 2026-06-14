# Calendário Acadêmico IFPA — Backend (API)

API em **FastAPI** do Sistema de Calendário Acadêmico do IFPA: autenticação (cadastro e
login com hash de senha e token JWT), controle de acesso por perfil e os módulos de
turmas, eventos, aulas e notificações.

## Rodar localmente

```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

Depois acesse a documentação interativa em: http://127.0.0.1:8000/docs

## Estrutura

```
main.py            # cria a aplicação e registra as rotas
app/
  routers/         # endpoints (rotas) da API
  schemas/         # contratos de dados (Pydantic)
  services/        # lógica de negócio (acesso ao banco)
  core/
    config.py      # configurações lidas do .env
    seguranca.py   # hash de senha (bcrypt) e token JWT
    permissoes.py  # controle de acesso por perfil
```

## Deploy

Configurado para o **Render** (ver `render.yaml`):

- Build: `pip install -r requirements.txt`
- Start: `uvicorn main:app --host 0.0.0.0 --port $PORT`

## Variáveis de ambiente (.env)

Copie `.env.example` para `.env` e preencha. Nunca envie o `.env` para o GitHub.
