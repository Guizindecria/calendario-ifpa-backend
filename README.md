# Sistema de Login e Cadastro — Backend

API de autenticação desenvolvida como parte do Projeto Integrador do Curso Técnico em
Informática Integrado ao Ensino Médio — IFPA, Campus Santarém.

**Orientador:** Prof. Robhyson Denys Rodrigues da Silva

---

## 1. O que o sistema faz

| Método | Rota              | Acesso        | Descrição                                   |
|--------|-------------------|---------------|---------------------------------------------|
| GET    | `/`               | Público       | Verifica se a API está no ar                |
| POST   | `/auth/cadastro`  | Público       | Cria uma conta nova                         |
| POST   | `/auth/login`     | Público       | Entra por nome de usuário, e-mail, CPF ou matrícula |
| GET    | `/auth/eu`        | Autenticado   | Dados da conta dona do token                |
| GET    | `/auth/usuarios`  | Administrador | Lista os usuários cadastrados               |

Documentação interativa gerada automaticamente em `/docs`.

### Tabela `usuario`

| Coluna | Tipo | Único | Papel |
|---|---|---|---|
| `id_usuario` | INT | PK | |
| `nome_usuario` | VARCHAR(30) | sim | **login** |
| `nome` | VARCHAR(50) | não | nome da pessoa (exibição) |
| `cpf` | CHAR(11) | sim | só dígitos, sem máscara |
| `matricula` | VARCHAR(20) | sim | |
| `email` | VARCHAR(100) | sim | |
| `hash_senha` | VARCHAR(255) | — | hash bcrypt |
| `tipo_perfil` | ENUM | — | 'Comum' / 'Administrador Geral' |

`nome_usuario` e `nome` são colunas distintas de propósito: o login precisa ser único
e sem espaços, enquanto o nome da pessoa aceita espaço, acento e pode se repetir —
dois alunos podem se chamar João Silva, mas não podem ter o mesmo login.

O CPF é guardado sem máscara para que `529.982.247-25` e `52998224725` não entrem como
dois cadastros diferentes. A formatação na tela é responsabilidade do frontend.

---

## 2. Arquitetura adotada

Escolhemos a **arquitetura em camadas**, na qual cada camada só conversa com a
camada imediatamente abaixo e nunca com a de cima:

```
Navegador
   ↓  JSON
routers/    → recebe a requisição e devolve a resposta (não contém regra de negócio)
   ↓
schemas/    → valida o formato dos dados (Pydantic)
   ↓
services/   → aplica as regras: senhas conferem? e-mail já existe?
   ↓
core/banco  → única camada que executa SQL
   ↓
Banco de dados
```

**Por que essa arquitetura.** Cada responsabilidade fica isolada em um lugar só, o
que traz três vantagens práticas para este projeto:

1. **Trocar o banco não afeta a regra de negócio.** Todo o SQL está em `core/banco.py`.
   Foi assim que conseguimos rodar em SQLite durante os testes e em MySQL na
   publicação, sem alterar uma linha das rotas ou dos serviços.
2. **Testar fica possível.** Dá para verificar a regra "senhas diferentes devem ser
   recusadas" chamando a função do serviço, sem precisar subir servidor nem banco.
3. **Divide o trabalho da dupla.** Um pode escrever as rotas enquanto o outro escreve
   as consultas, porque a fronteira entre as camadas está definida.

**Estrutura de pastas:**

```
main.py                  # cria a aplicação, configura CORS e registra as rotas
requirements.txt         # dependências com versão fixada
render.yaml              # configuração de publicação
.env.example             # modelo das variáveis de ambiente
app/
  routers/auth.py        # endpoints de autenticação
  schemas/auth.py        # contratos de entrada e saída (Pydantic)
  services/auth.py       # regras de negócio
  core/
    config.py            # configurações lidas do .env
    banco.py             # conexão e consultas SQL
    seguranca.py         # hash de senha (bcrypt) e token (JWT)
    permissoes.py        # controle de acesso por perfil
```

---

## 3. Ferramentas e justificativas

| Ferramenta | Para quê | Por que essa e não outra |
|---|---|---|
| **Python 3.12** | Linguagem | Já usada em sala; sintaxe legível para quem está aprendendo |
| **FastAPI** | Framework da API | Valida os dados de entrada sozinho e gera a documentação `/docs` automaticamente, o que dispensa escrever essa documentação à mão. Comparado ao Flask, evita bibliotecas extras para a mesma tarefa; comparado ao Django, não traz painel administrativo e ORM que este projeto não usaria |
| **Pydantic** | Validação | Declara-se o formato esperado uma vez e ele rejeita o que não se encaixa antes de a rota executar |
| **bcrypt** | Hash das senhas | Algoritmo próprio para senhas: aplica *salt* automático (duas senhas iguais geram hashes diferentes) e é propositalmente lento, dificultando tentativas por força bruta. MD5 e SHA-256 são rápidos demais e inadequados para senhas |
| **JWT (python-jose)** | Sessão do usuário | O servidor não precisa guardar sessões: os dados vão assinados dentro do próprio token. Qualquer alteração no conteúdo invalida a assinatura |
| **MySQL** | Banco de produção | Padrão relacional já estudado na disciplina de Banco de Dados |
| **SQLite** | Banco de testes | Arquivo local, sem instalação — permite desenvolver sem depender da internet |
| **PyMySQL** | Driver MySQL | Escrito em Python puro, instala sem compilador no ambiente de publicação |
| **Render** | Publicação | Plano gratuito e integração direta com o GitHub |
| **Git / GitHub** | Versionamento | Histórico de alterações e trabalho simultâneo da dupla |

### Quem cria as tabelas

O script `.sql` da equipe de banco é a fonte da verdade da estrutura. A API só cria a
tabela automaticamente quando `CRIAR_TABELAS=True`, e o padrão é `False`.

O motivo é concreto: se a API criasse a tabela num formato ligeiramente diferente do
`.sql` oficial, o `CREATE TABLE IF NOT EXISTS` daquele script não corrigiria nada
depois — a tabela já existiria, errada, e o problema só apareceria quando algum campo
parasse de gravar. Foi exatamente esse conflito que encontramos entre a criação
automática do código e os dois scripts do modelo.

### Decisões de segurança

- **Senha nunca é armazenada.** O banco guarda apenas o hash bcrypt. Nem os
  desenvolvedores conseguem ler a senha de um usuário.
- **Erro de login é genérico.** "E-mail ou senha incorretos" é devolvido nos dois
  casos, de propósito. Mensagens distintas revelariam quais e-mails estão cadastrados.
- **Segredos ficam fora do repositório.** `JWT_SECRET` e a senha do banco vêm de
  variáveis de ambiente. O `.env` está no `.gitignore` e o `render.yaml` usa
  `sync: false` para que os valores sejam digitados no painel do Render.
- **CPF é validado no servidor também.** O dígito verificador é conferido tanto no
  JavaScript quanto no backend. A validação do navegador pode ser desligada pelas
  ferramentas de desenvolvedor, então ela é conveniência, não garantia.
- **CPF não trafega nas listagens.** É dado pessoal e não há motivo para incluí-lo em
  `/auth/eu` nem em `/auth/usuarios`.
- **Validação acontece nas duas pontas.** O JavaScript valida no navegador por
  conveniência (resposta imediata ao usuário), mas essa validação pode ser burlada
  pelas ferramentas de desenvolvedor. Por isso o backend valida tudo de novo — é ele
  que decide de fato.

---

## 4. Metodologia de trabalho

- Desenvolvimento **incremental**: primeiro o cadastro funcionando de ponta a ponta,
  depois o login, depois o controle de acesso por perfil.
- **Backend antes da integração**: as rotas foram testadas isoladamente pela página
  `/docs` antes de conectar o frontend, o que separa "erro na tela" de "erro na API".
- **Versionamento com Git**, com mensagens de commit descrevendo o que mudou.

---

## 5. Como rodar na sua máquina

```bash
# 1. Instalar as dependências
pip install -r requirements.txt

# 2. Criar o arquivo de configuração a partir do modelo
cp .env.example .env

# 3. Gerar a chave secreta e colar no campo JWT_SECRET do .env
python -c "import secrets; print(secrets.token_urlsafe(32))"

# 4. Subir a API (DB_ENGINE=sqlite dispensa instalar banco)
uvicorn main:app --reload
```

Acesse: <http://127.0.0.1:8000/docs>

---

## 6. Publicação

Configurado para o Render através do `render.yaml`:

- **Build:** `pip install -r requirements.txt`
- **Start:** `uvicorn main:app --host 0.0.0.0 --port $PORT`

As variáveis marcadas com `sync: false` precisam ser preenchidas no painel do Render.
