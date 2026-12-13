-- Executar o script INTEIRO (Alt+X) na conexao com o banco vra.
-- Preserva N/A e a duplicata da fonte; converte null somente nos horarios.

DO $$
BEGIN
    IF current_database() <> 'vra' THEN
        RAISE EXCEPTION 'Conecte ao banco vra antes de executar.';
    END IF;
    IF (SELECT COUNT(*) FROM staging.vra_original) <> 88013 THEN
        RAISE EXCEPTION 'A tabela auxiliar deve conter exatamente 88013 registros.';
    END IF;
    IF EXISTS (SELECT 1 FROM public.ocorrencia_voo) THEN
        RAISE EXCEPTION 'ocorrencia_voo ja possui dados. Carga cancelada para evitar repeticao.';
    END IF;
END $$;

CREATE TEMP TABLE carga_convertida ON COMMIT DROP AS
SELECT
    icao_empresa,
    numero_voo,
    codigo_autorizacao,
    codigo_tipo_linha,
    icao_origem,
    icao_destino,
    NULLIF(partida_prevista, 'null')::TIMESTAMP AS partida_prevista,
    NULLIF(partida_real, 'null')::TIMESTAMP AS partida_real,
    NULLIF(chegada_prevista, 'null')::TIMESTAMP AS chegada_prevista,
    NULLIF(chegada_real, 'null')::TIMESTAMP AS chegada_real,
    situacao,
    codigo_justificativa
FROM staging.vra_original;

INSERT INTO public.empresa_aerea (icao_empresa)
SELECT DISTINCT icao_empresa FROM carga_convertida WHERE TRUE
ON CONFLICT DO NOTHING;

INSERT INTO public.aerodromo (icao_aerodromo)
SELECT icao_origem FROM carga_convertida
UNION
SELECT icao_destino FROM carga_convertida WHERE TRUE
ON CONFLICT DO NOTHING;

INSERT INTO public.autorizacao (codigo_autorizacao)
SELECT DISTINCT codigo_autorizacao FROM carga_convertida WHERE TRUE
ON CONFLICT DO NOTHING;

INSERT INTO public.tipo_linha (codigo_tipo_linha)
SELECT DISTINCT codigo_tipo_linha FROM carga_convertida WHERE TRUE
ON CONFLICT DO NOTHING;

INSERT INTO public.situacao_voo (situacao)
SELECT DISTINCT situacao FROM carga_convertida WHERE TRUE
ON CONFLICT DO NOTHING;

INSERT INTO public.ocorrencia_voo (
    icao_empresa, numero_voo, codigo_autorizacao, codigo_tipo_linha,
    icao_origem, icao_destino, partida_prevista, partida_real,
    chegada_prevista, chegada_real, situacao, codigo_justificativa
)
SELECT
    icao_empresa, numero_voo, codigo_autorizacao, codigo_tipo_linha,
    icao_origem, icao_destino, partida_prevista, partida_real,
    chegada_prevista, chegada_real, situacao, codigo_justificativa
FROM carga_convertida;

-- Conferencia dos valores, incluindo a quantidade de repeticoes de cada linha.
DO $$
BEGIN
    IF (SELECT COUNT(*) FROM public.ocorrencia_voo) <> 88013 THEN
        RAISE EXCEPTION 'Quantidade de ocorrencias divergente.';
    END IF;
    IF EXISTS (
        (SELECT * FROM carga_convertida
         EXCEPT ALL
         SELECT icao_empresa::TEXT, numero_voo, codigo_autorizacao,
                codigo_tipo_linha, icao_origem::TEXT, icao_destino::TEXT,
                partida_prevista, partida_real, chegada_prevista, chegada_real,
                situacao, codigo_justificativa
         FROM public.ocorrencia_voo)
        UNION ALL
        (SELECT icao_empresa::TEXT, numero_voo, codigo_autorizacao,
                codigo_tipo_linha, icao_origem::TEXT, icao_destino::TEXT,
                partida_prevista, partida_real, chegada_prevista, chegada_real,
                situacao, codigo_justificativa
         FROM public.ocorrencia_voo
         EXCEPT ALL
         SELECT * FROM carga_convertida)
    ) THEN
        RAISE EXCEPTION 'Os valores finais diferem da tabela auxiliar.';
    END IF;
    IF (SELECT COUNT(*) FROM public.empresa_aerea) <> 80
       OR (SELECT COUNT(*) FROM public.aerodromo) <> 253
       OR (SELECT COUNT(*) FROM public.autorizacao) <> 10
       OR (SELECT COUNT(*) FROM public.tipo_linha) <> 4
       OR (SELECT COUNT(*) FROM public.situacao_voo) <> 2 THEN
        RAISE EXCEPTION 'Quantidade dos cadastros divergente do dataset.';
    END IF;
END $$;

