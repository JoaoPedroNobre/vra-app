-- Executar a partir da raiz do repositório com psql -v ON_ERROR_STOP=1.
BEGIN;
SELECT pg_advisory_xact_lock(826833);
SELECT to_regclass('staging.carga_concluida') IS NOT NULL AS carregado \gset
\if :carregado
  \echo Banco ja inicializado. Mantendo os dados atuais.
\else
  \ir 01_projeto_fisico.sql
  \ir 02_criar_staging.sql
  \copy staging.vra_original FROM 'dados/vra_importacao.csv' WITH (FORMAT csv, HEADER true, DELIMITER ';', ENCODING 'UTF8')
  \ir 03_popular_tabelas.sql
  CREATE TABLE staging.carga_concluida AS SELECT CURRENT_TIMESTAMP AS carregado_em;
\endif
COMMIT;
