# VRA · Ocorrências de voo

Aplicação local para consultar e manter ocorrências de voo e executar cinco análises SQL no PostgreSQL. O conjunto inicial tem 88.013 registros de agosto de 2026. A interface usa Streamlit, e a comunicação com o banco usa Psycopg 3.

## Executar com Docker

1. Instale e inicie o Docker Desktop ou o Docker Engine com o plugin Compose. Confira a instalação com `docker info` e `docker compose version`. A primeira execução precisa de internet para baixar as imagens e pacotes.
2. Abra o terminal na pasta que contém `compose.yaml`. No Linux ou macOS, execute `cp .env.example .env`. No PowerShell, use `Copy-Item .env.example .env`.
3. Edite `.env` e preencha `POSTGRES_PASSWORD` com uma senha local de sua escolha. Ela será usada na criação do volume. A porta da aplicação é definida em `APP_PORT` (padrão 8501).
4. Execute `docker compose up --build -d`. A primeira execução cria as seis tabelas, importa o CSV e verifica os registros. Aguarde `docker compose logs carga` mostrar `COMMIT`. O serviço `carga` termina após a importação.
5. Abra <http://localhost:8501>. Para consultar o estado, use `docker compose ps -a` e, para ver os logs da interface, `docker compose logs app`.

Para encerrar, execute `docker compose down`. O volume `pgdata` guarda os registros. Para retomar, execute `docker compose up -d`. A opção `down -v` apaga o volume e suas alterações.

## Demonstração do CRUD

1. Em **Ocorrências → Cadastrar**, escolha empresa, origem, destino, tipo de linha, autorização e situação. Use `TST01` como número do voo. Horários usam a referência de Brasília e aceitam valores vazios. Clique em **Cadastrar ocorrência** e anote o ID mostrado.
2. Em **Consultar por ID**, informe esse ID e clique em **Abrir ocorrência**. A tela mostra os dados lidos do banco.
3. Altere o número para `TST02` e clique em **Salvar alterações**. Abra o mesmo ID novamente para conferir a alteração.
4. Expanda **Excluir ocorrência**, marque a confirmação do ID e clique em **Excluir definitivamente**. Uma nova consulta por esse ID deve retornar “ID não encontrado”.
5. Em **Pesquisar**, filtre por empresa, situação ou número exato do voo. A tabela exibe até 25 ocorrências por página.

## Análises

Em **Análises**, escolha a pergunta e abra **Ver SQL** para consultar o código executado. As consultas usam os dados atuais do banco.

| Consulta | Interpretação no conjunto inicial |
|---|---|
| Empresas com mais registros | TAM lidera com 26.699 ocorrências, incluindo cancelamentos. |
| Situação dos voos | 85.524 realizados e 2.489 cancelados (97,17% e 2,83%). |
| Rotas com mais registros | SBRJ para SBSP aparece 1.585 vezes. Cada sentido conta separadamente. |
| Dias com mais registros | 28/08/2026 tem 2.965 registros. A referência é a partida prevista ou, na ausência dela, a real. |
| Diferença média entre horários | Para os 83.225 realizados com os quatro horários, real menos previsto resulta em +7,90 min na partida e +5,06 min na chegada. |

## Publicar no GitHub e usar em outro computador

Crie um repositório vazio no GitHub. Use **esta pasta**, com `compose.yaml` em sua raiz, como repositório. Dentro dela, após preencher `.env`, execute os comandos abaixo. Substitua `SEU_USUARIO` e `SEU_REPOSITORIO` pelos valores reais.

```bash
git init -b main
git add .
git status --short
git commit -m "Aplicação VRA com Streamlit e PostgreSQL"
git remote add origin https://github.com/SEU_USUARIO/SEU_REPOSITORIO.git
git push -u origin main
```

Na revisão do `git status`, devem aparecer `.env.example`, `sql/`, `dados/`, o código e os arquivos do Docker. O `.gitignore` exclui `.env`. Faça login no GitHub quando solicitado pelo Git.

No outro computador, com Git e Docker instalados, execute `git clone https://github.com/SEU_USUARIO/SEU_REPOSITORIO.git`, entre na pasta clonada e siga os passos de **Executar com Docker**. Cada computador recebe seu próprio banco. Os dados de partida vêm do CSV incluído no repositório. Alterações posteriores ficam no volume local de cada máquina.

## Dados e configuração

`dados/vra_importacao.csv` é a cópia preparada de `VRA_20268.csv`, do conjunto [Voo Regular Ativo da ANAC](https://www.anac.gov.br/acesso-a-informacao/dados-abertos/areas-de-atuacao/voos-e-operacoes-aereas/voo-regular-ativo-vra). A preparação substituiu a linha de metadados e o cabeçalho original pelos nomes usados na carga. Os registros foram preservados, inclusive a duplicata da fonte. Os scripts em `sql/` convertem o literal `null` nos horários e preenchem os cadastros antes de inserir as ocorrências.

O Compose usa uma rede interna e expõe a interface apenas em `127.0.0.1`. O PostgreSQL do projeto roda no serviço `db`, separado de bancos já instalados. Para usar diretamente um banco `vra` já populado, instale as dependências em um ambiente Python 3.12, configure `PGHOST`, `PGPORT`, `PGDATABASE`, `PGUSER` e `PGPASSWORD` no ambiente local e execute `python -m streamlit run app.py --server.address=127.0.0.1`. Nesse modo as gravações atingem o banco indicado por essas variáveis.
