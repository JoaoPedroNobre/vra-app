import psycopg
from psycopg.rows import dict_row
from psycopg import sql

CAMPOS = ('icao_empresa', 'numero_voo', 'codigo_autorizacao', 'codigo_tipo_linha',
          'icao_origem', 'icao_destino', 'partida_prevista', 'partida_real',
          'chegada_prevista', 'chegada_real', 'situacao', 'codigo_justificativa')
CADASTROS = {'empresa_aerea': 'icao_empresa', 'aerodromo': 'icao_aerodromo',
             'autorizacao': 'codigo_autorizacao', 'tipo_linha': 'codigo_tipo_linha',
             'situacao_voo': 'situacao'}


def executar(comando, valores=()):
    # libpq recebe host, banco, usuário e senha das variáveis PG*.
    with psycopg.connect(connect_timeout=5, row_factory=dict_row) as conn:
        return conn.execute(comando, valores).fetchall()


def opcoes():
    with psycopg.connect(connect_timeout=5) as conn:
        return {t: [r[0] for r in conn.execute(sql.SQL('SELECT {} FROM public.{} ORDER BY 1')
                    .format(sql.Identifier(c), sql.Identifier(t)))] for t, c in CADASTROS.items()}


def buscar(empresa, numero, situacao, pagina):
    partes, valores = [], []
    for campo, valor in [('icao_empresa', empresa), ('numero_voo', numero), ('situacao', situacao)]:
        if valor:
            partes.append(sql.SQL('{} = %s').format(sql.Identifier(campo)))
            valores.append(valor)
    filtro = sql.SQL(' WHERE ') + sql.SQL(' AND ').join(partes) if partes else sql.SQL('')
    return executar(sql.SQL('SELECT id_ocorrencia, icao_empresa, numero_voo, icao_origem, icao_destino, '
                            'partida_prevista, situacao FROM public.ocorrencia_voo') + filtro +
                    sql.SQL(' ORDER BY id_ocorrencia DESC LIMIT 26 OFFSET %s'), [*valores, pagina * 25])


def obter(ident):
    rows = executar('SELECT *, xmin::text AS versao FROM public.ocorrencia_voo WHERE id_ocorrencia=%s', (ident,))
    return rows[0] if rows else None


def gravar(dados, atual=None):
    nomes = list(map(sql.Identifier, CAMPOS))
    valores = [dados[c] for c in CAMPOS]
    if atual is None:
        comando = sql.SQL('INSERT INTO public.ocorrencia_voo ({}) VALUES ({})').format(
            sql.SQL(', ').join(nomes), sql.SQL(', ').join(sql.Placeholder() for _ in nomes))
    else:
        comando = sql.SQL('UPDATE public.ocorrencia_voo SET {} WHERE id_ocorrencia=%s AND xmin::text=%s').format(
            sql.SQL(', ').join(sql.SQL('{}=%s').format(c) for c in nomes))
        valores.extend([atual['id_ocorrencia'], atual['versao']])
    rows = executar(comando + sql.SQL(' RETURNING id_ocorrencia'), valores)
    if not rows:
        raise ValueError('O registro mudou. Abra a ocorrência novamente.')
    return rows[0]['id_ocorrencia']


def excluir(atual):
    rows = executar('DELETE FROM public.ocorrencia_voo WHERE id_ocorrencia=%s AND xmin::text=%s RETURNING id_ocorrencia',
                    (atual['id_ocorrencia'], atual['versao']))
    if not rows:
        raise ValueError('O registro mudou. Abra a ocorrência novamente.')
