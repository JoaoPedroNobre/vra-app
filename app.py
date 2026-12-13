from datetime import datetime

import psycopg
import streamlit as st

import db
from analises import CONSULTAS

st.set_page_config(page_title='VRA · Ocorrências de voo', layout='wide')


def concluir(mensagem):
    st.session_state['aviso'] = mensagem
    st.session_state.pop('aberto', None)
    st.rerun()


def formulario(opcoes, atual=None):
    voo = atual or {}
    def selecao(rotulo, tabela, campo):
        itens = opcoes[tabela]
        return st.selectbox(rotulo, itens, index=itens.index(voo[campo]) if atual else None,
                            placeholder='Selecione um código')

    chave = f"editar_{voo['id_ocorrencia']}_{voo['versao']}" if atual else 'novo_voo'
    with st.form(chave):
        a, b = st.columns(2)
        with a:
            empresa = selecao('Empresa aérea', 'empresa_aerea', 'icao_empresa')
            origem = selecao('Origem', 'aerodromo', 'icao_origem')
            autorizacao = selecao('Autorização', 'autorizacao', 'codigo_autorizacao')
        with b:
            numero = st.text_input('Número do voo', voo.get('numero_voo', ''), max_chars=5).strip()
            destino = selecao('Destino', 'aerodromo', 'icao_destino')
            linha = selecao('Tipo de linha', 'tipo_linha', 'codigo_tipo_linha')
        situacao = selecao('Situação', 'situacao_voo', 'situacao')
        st.caption('Horários de Brasília. Use AAAA-MM-DD HH:MM ou deixe o campo vazio.')
        horas = {}
        for campo, rotulo in [('partida_prevista','Partida prevista'), ('partida_real','Partida real'),
                              ('chegada_prevista','Chegada prevista'), ('chegada_real','Chegada real')]:
            valor = voo.get(campo)
            horas[campo] = st.text_input(rotulo, valor.isoformat(sep=' ') if valor else '').strip()
        justificativa = st.text_input('Código de justificativa (opcional)', voo.get('codigo_justificativa') or '')
        enviado = st.form_submit_button('Salvar alterações' if atual else 'Cadastrar ocorrência')
    if enviado:
        if not all((numero, empresa, origem, destino, autorizacao, linha, situacao)):
            st.warning('Preencha o número do voo e selecione os seis códigos.')
            return
        try:
            horarios = {k: datetime.fromisoformat(v) if v else None for k, v in horas.items()}
            if any(h and h.tzinfo for h in horarios.values()):
                raise ValueError
        except ValueError:
            st.warning('Confira as datas e horas. Exemplo: 2026-08-01 09:30.')
            return
        dados = dict(icao_empresa=empresa, numero_voo=numero, codigo_autorizacao=autorizacao,
                     codigo_tipo_linha=linha, icao_origem=origem, icao_destino=destino,
                     situacao=situacao, codigo_justificativa=justificativa or None, **horarios)
        ident = db.gravar(dados, atual)
        concluir(f'Ocorrência {ident} salva. Use o ID para consultá-la.')


def ocorrencias():
    cad = db.opcoes()
    acao = st.radio('Operação', ['Pesquisar', 'Cadastrar', 'Consultar por ID'], horizontal=True)
    if acao == 'Cadastrar':
        formulario(cad)
    elif acao == 'Pesquisar':
        a, b, c = st.columns(3)
        empresa = a.selectbox('Empresa', [None, *cad['empresa_aerea']], format_func=lambda v: v or 'Todas')
        numero = b.text_input('Número do voo', max_chars=5).strip()
        situacao = c.selectbox('Situação', [None, *cad['situacao_voo']], format_func=lambda v: v or 'Todas')
        filtros = (empresa, numero, situacao)
        if st.session_state.get('filtros') != filtros:
            st.session_state.update(filtros=filtros, pagina=0)
        pagina = st.session_state.pagina
        rows = db.buscar(*filtros, pagina)
        if rows:
            st.dataframe(rows[:25], hide_index=True, width='stretch')
        else:
            st.info('Nenhuma ocorrência nesta página.')
        a, b, c = st.columns(3)
        if a.button('Anterior', disabled=pagina==0):
            st.session_state.pagina -= 1
            st.rerun()
        b.write(f'Página {pagina + 1}')
        if c.button('Próxima', disabled=len(rows)<=25):
            st.session_state.pagina += 1
            st.rerun()
    else:
        with st.form('por_id'):
            ident = st.number_input('ID da ocorrência', min_value=1, step=1)
            abrir = st.form_submit_button('Abrir ocorrência')
        if abrir:
            st.session_state.aberto = db.obter(ident)
            if not st.session_state.aberto:
                st.info('ID não encontrado.')
        atual = st.session_state.get('aberto')
        if atual:
            st.subheader(f"Ocorrência {atual['id_ocorrencia']} · {atual['numero_voo']}")
            st.write(f"{atual['icao_empresa']} · {atual['icao_origem']} → {atual['icao_destino']} · {atual['situacao']}")
            formulario(cad, atual)
            with st.expander('Excluir ocorrência'):
                confirmado = st.checkbox(f"Confirmo a exclusão do ID {atual['id_ocorrencia']}", key=f"conf_{atual['id_ocorrencia']}_{atual['versao']}")
                if st.button('Excluir definitivamente', disabled=not confirmado):
                    db.excluir(atual)
                    concluir(f"Ocorrência {atual['id_ocorrencia']} excluída.")


area = st.sidebar.radio('VRA · Agosto de 2026', ['Ocorrências', 'Análises'])
st.title('Ocorrências de voo' if area == 'Ocorrências' else 'Análises de voos')
if aviso := st.session_state.pop('aviso', None):
    st.success(aviso)
try:
    if area == 'Ocorrências':
        ocorrencias()
    else:
        escolha = st.selectbox('Consulta', list(CONSULTAS))
        st.dataframe(db.executar(CONSULTAS[escolha]), hide_index=True, width='stretch')
        with st.expander('Ver SQL'):
            st.code(CONSULTAS[escolha], language='sql')
except psycopg.OperationalError:
    st.error('Falha na conexão com o PostgreSQL. Confira o serviço db e as credenciais locais.')
except psycopg.IntegrityError:
    st.error('O PostgreSQL recusou os dados. Confira os códigos e os campos obrigatórios.')
except psycopg.Error:
    st.error('A operação falhou. Confira se a carga inicial terminou e se o usuário tem permissão.')
except ValueError as erro:
    st.warning(str(erro))
