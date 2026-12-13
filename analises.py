CONSULTAS = {
    'Empresas com mais registros': '''SELECT icao_empresa AS empresa, COUNT(*) AS registros
FROM public.ocorrencia_voo GROUP BY icao_empresa
ORDER BY registros DESC, icao_empresa LIMIT 10''',
    'Situação dos voos': '''SELECT situacao, COUNT(*) AS quantidade,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS percentual
FROM public.ocorrencia_voo GROUP BY situacao ORDER BY quantidade DESC''',
    'Rotas com mais registros': '''SELECT icao_origem, icao_destino, COUNT(*) AS registros
FROM public.ocorrencia_voo GROUP BY icao_origem, icao_destino
ORDER BY registros DESC, icao_origem, icao_destino LIMIT 10''',
    'Dias com mais registros': '''SELECT COALESCE(partida_prevista, partida_real)::date AS dia, COUNT(*) AS registros
FROM public.ocorrencia_voo WHERE COALESCE(partida_prevista, partida_real) IS NOT NULL
GROUP BY dia ORDER BY registros DESC, dia LIMIT 10''',
    'Diferença média entre horários': '''SELECT COUNT(*) AS registros_comparaveis,
       ROUND(AVG(EXTRACT(EPOCH FROM (partida_real - partida_prevista)) / 60), 2) AS media_partida_min,
       ROUND(AVG(EXTRACT(EPOCH FROM (chegada_real - chegada_prevista)) / 60), 2) AS media_chegada_min
FROM public.ocorrencia_voo WHERE situacao = 'REALIZADO'
  AND partida_prevista IS NOT NULL AND partida_real IS NOT NULL
  AND chegada_prevista IS NOT NULL AND chegada_real IS NOT NULL''',
}
