-- PostgreSQL. Executar apenas em um banco novo/dedicado ao trabalho.
CREATE TABLE public.empresa_aerea (
    icao_empresa CHAR(3) PRIMARY KEY
);
CREATE TABLE public.aerodromo (
    icao_aerodromo CHAR(4) PRIMARY KEY
);
CREATE TABLE public.autorizacao (
    codigo_autorizacao VARCHAR(1) PRIMARY KEY
);
CREATE TABLE public.tipo_linha (
    codigo_tipo_linha VARCHAR(1) PRIMARY KEY
);
CREATE TABLE public.situacao_voo (
    situacao VARCHAR(9) PRIMARY KEY
);
CREATE TABLE public.ocorrencia_voo (
    id_ocorrencia BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    icao_empresa CHAR(3) NOT NULL REFERENCES public.empresa_aerea(icao_empresa) ON DELETE RESTRICT,
    numero_voo VARCHAR(5) NOT NULL,
    codigo_autorizacao VARCHAR(1) NOT NULL REFERENCES public.autorizacao(codigo_autorizacao) ON DELETE RESTRICT,
    codigo_tipo_linha VARCHAR(1) NOT NULL REFERENCES public.tipo_linha(codigo_tipo_linha) ON DELETE RESTRICT,
    icao_origem CHAR(4) NOT NULL REFERENCES public.aerodromo(icao_aerodromo) ON DELETE RESTRICT,
    icao_destino CHAR(4) NOT NULL REFERENCES public.aerodromo(icao_aerodromo) ON DELETE RESTRICT,
    partida_prevista TIMESTAMP,
    partida_real TIMESTAMP,
    chegada_prevista TIMESTAMP,
    chegada_real TIMESTAMP,
    situacao VARCHAR(9) NOT NULL REFERENCES public.situacao_voo(situacao) ON DELETE RESTRICT,
    codigo_justificativa TEXT
);
CREATE INDEX idx_ocorrencia_empresa_partida ON public.ocorrencia_voo (icao_empresa, partida_prevista);
CREATE INDEX idx_ocorrencia_rota_partida ON public.ocorrencia_voo (icao_origem, icao_destino, partida_prevista);
CREATE INDEX idx_ocorrencia_partida ON public.ocorrencia_voo (partida_prevista);
COMMENT ON TABLE public.ocorrencia_voo IS 'Etapas de voo importadas integralmente do VRA; duplicatas da fonte preservadas.';
COMMENT ON COLUMN public.ocorrencia_voo.partida_prevista IS 'Horario de Brasilia, conforme referencia do dataset; sem conversao de fuso.';
