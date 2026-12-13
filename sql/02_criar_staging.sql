-- Executar no banco vra. Tabela auxiliar para receber o CSV pelo DBeaver.
CREATE SCHEMA IF NOT EXISTS staging;

CREATE TABLE staging.vra_original (
    icao_empresa TEXT,
    numero_voo TEXT,
    codigo_autorizacao TEXT,
    codigo_tipo_linha TEXT,
    icao_origem TEXT,
    icao_destino TEXT,
    partida_prevista TEXT,
    partida_real TEXT,
    chegada_prevista TEXT,
    chegada_real TEXT,
    situacao TEXT,
    codigo_justificativa TEXT
);
