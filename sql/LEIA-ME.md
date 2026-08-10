# Pasta sql/

Coloque aqui os dois arquivos do modelo de dados:

- `modelologico_login.mwb` — o modelo do MySQL Workbench
- `schema_login.sql` — o script exportado por
  `File → Export → Forward Engineer SQL CREATE Script`

Use as versões atualizadas (com as colunas `nome`, `cpf` e `matricula`),
não as antigas. Elas estão na sua máquina, na pasta onde você salvou o
modelo do Workbench.

## Estrutura esperada da tabela `usuario`

| Coluna | Tipo | Único | Papel |
|---|---|---|---|
| `id_usuario` | INT AUTO_INCREMENT | PK | |
| `nome_usuario` | VARCHAR(30) | sim | login |
| `nome` | VARCHAR(50) | não | nome da pessoa |
| `cpf` | CHAR(11) | sim | só dígitos, sem máscara |
| `matricula` | VARCHAR(20) | sim | |
| `email` | VARCHAR(100) | sim | |
| `hash_senha` | VARCHAR(255) | — | hash bcrypt (60 caracteres) |
| `criado_em` | DATETIME | — | default CURRENT_TIMESTAMP |
| `tipo_perfil` | ENUM('Comum','Administrador Geral') | — | |

A API espera exatamente esta estrutura. Se alguma coluna ou índice UNIQUE
faltar, o cadastro ou o login deixam de funcionar.
