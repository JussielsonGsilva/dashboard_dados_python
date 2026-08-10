"""
Testes do painel de análise de vendas.

Executam o app de verdade através do AppTest — framework oficial do Streamlit —
e conferem o que a interface realmente renderiza, não o que o código parece fazer.

Como rodar (a partir da raiz do projeto):
    python -m unittest discover -s testes -v
"""
import json
import re
import unittest
import warnings

import pandas as pd
from streamlit.testing.v1 import AppTest

CAMINHO_APP = "src/app.py"
CAMINHO_DADOS = "data/vendas.csv"
OPCAO_TODAS = "Todas as categorias"


def executar_app(categoria=None):
    """
    Executa o app e, opcionalmente, seleciona uma categoria no filtro.

    @param categoria  Texto da opção a selecionar no filtro. None mantém o padrão.
    @return           Objeto AppTest já executado, pronto para inspeção.
    """
    app = AppTest.from_file(CAMINHO_APP, default_timeout=60)
    app.run()
    if categoria is not None:
        app.selectbox[0].select(categoria).run()
    return app


def buscar_indicador(app, prefixo):
    """
    Procura entre os textos renderizados o indicador que começa com um prefixo.

    @param app      Objeto AppTest já executado
    @param prefixo  Início do rótulo procurado, ex: "Ticket médio"
    @return         Texto do indicador sem os asteriscos, ou None se não achar
    """
    for elemento in app.markdown:
        texto = elemento.value.replace("**", "").strip()
        if texto.startswith(prefixo):
            return texto
    return None


# Padrão monetário brasileiro: ponto separando milhar, vírgula no decimal.
# Ex.: "R$ 23.920,00" e "R$ 2.392,00" passam; "R$ 23,920.00" não.
PADRAO_MOEDA_BR = re.compile(r"R\$ \d{1,3}(\.\d{3})*,\d{2}$")


def extrair_valor_monetario(texto):
    """
    Lê o número de um texto no formato brasileiro e devolve como float.

    Serve para conferir o valor sem depender da função de formatação do app —
    o teste refaz a leitura em vez de repetir a implementação.

    @param texto  Trecho contendo algo como 'R$ 23.920,00'
    @return       Valor como float (23920.0), ou None se não encontrar
    """
    encontrado = re.search(r"R\$ ([\d.]+,\d{2})", texto)
    if encontrado is None:
        return None
    return float(encontrado.group(1).replace(".", "").replace(",", "."))


def contar_barras(elemento_grafico):
    """
    Conta quantas barras um gráfico Plotly renderizou.

    O Streamlit entrega a figura como JSON em `proto.spec` — gráficos não são
    widgets e por isso não têm `.value`. Como o app usa `color="categoria"`,
    o Plotly cria um traço por categoria, então é preciso somar os pontos de
    todos os traços.

    @param elemento_grafico  Elemento plotly_chart devolvido pelo AppTest
    @return                  Número total de barras da figura
    """
    figura = json.loads(elemento_grafico.proto.spec)
    return sum(len(traco.get("x", [])) for traco in figura["data"])


class TesteFiltroCategoria(unittest.TestCase):
    """O filtro precisa permitir ver a base inteira, não só um recorte."""

    def teste_filtro_oferece_opcao_de_ver_todas_as_categorias(self):
        app = executar_app()
        self.assertIn(OPCAO_TODAS, list(app.selectbox[0].options))

    def teste_opcao_todas_e_o_padrao_ao_abrir_o_painel(self):
        app = executar_app()
        self.assertEqual(app.selectbox[0].value, OPCAO_TODAS)


class TesteIndicadorCategoriaMaisVendida(unittest.TestCase):
    """
    Com a base inteira à vista, o indicador precisa comparar as categorias
    de verdade — e não devolver a própria categoria selecionada.
    """

    def teste_com_todas_as_categorias_aponta_a_realmente_lider(self):
        # Na base: Eletrônicos soma 37 unidades, Móveis soma 7.
        app = executar_app(OPCAO_TODAS)
        indicador = buscar_indicador(app, "Categoria mais vendida")
        self.assertIn("Eletrônicos", indicador)
        self.assertIn("37", indicador)


class TesteTicketMedio(unittest.TestCase):
    """
    Ticket médio é receita dividida pelo número de vendas — não a média
    do preço unitário, que é outra métrica.
    """

    def teste_ticket_medio_e_receita_dividida_pelo_numero_de_vendas(self):
        dados = pd.read_csv(CAMINHO_DADOS)
        receita = (dados["quantidade"] * dados["preco"]).sum()
        esperado = receita / len(dados)  # 23.920 / 10 = 2.392,00

        app = executar_app(OPCAO_TODAS)
        indicador = buscar_indicador(app, "Ticket médio")

        self.assertEqual(extrair_valor_monetario(indicador), esperado)


class TesteFormatoMonetario(unittest.TestCase):
    """
    Os valores em reais precisam sair no padrão brasileiro.

    O f-string ':,.2f' do Python produz o padrão americano — "R$ 23,920.00"
    é lido como vinte e três reais e noventa e dois centavos por quem está
    acostumado com a vírgula decimal.
    """

    def teste_receita_total_usa_ponto_no_milhar_e_virgula_no_decimal(self):
        app = executar_app(OPCAO_TODAS)
        indicador = buscar_indicador(app, "Receita total")

        # Na base: 23.920,00 — valor com milhar, que expõe a diferença.
        self.assertRegex(indicador, PADRAO_MOEDA_BR)
        self.assertEqual(extrair_valor_monetario(indicador), 23920.00)

    def teste_ticket_medio_usa_ponto_no_milhar_e_virgula_no_decimal(self):
        app = executar_app(OPCAO_TODAS)
        indicador = buscar_indicador(app, "Ticket médio")

        self.assertRegex(indicador, PADRAO_MOEDA_BR)
        self.assertEqual(extrair_valor_monetario(indicador), 2392.00)

    def teste_valor_sem_milhar_tambem_sai_no_padrao(self):
        dados = pd.read_csv(CAMINHO_DADOS)
        receita_moveis = dados[dados["categoria"] == "Móveis"]
        esperado = (receita_moveis["quantidade"] * receita_moveis["preco"]).sum()

        app = executar_app("Móveis")
        indicador = buscar_indicador(app, "Receita total")

        self.assertRegex(indicador, PADRAO_MOEDA_BR)
        self.assertEqual(extrair_valor_monetario(indicador), esperado)


class TesteGraficoPorCategoria(unittest.TestCase):
    """Um gráfico de comparação entre categorias precisa de mais de uma barra."""

    def teste_grafico_de_categorias_mostra_todas_as_categorias_da_base(self):
        dados = pd.read_csv(CAMINHO_DADOS)
        total_categorias = dados["categoria"].nunique()

        app = executar_app(OPCAO_TODAS)
        barras = contar_barras(app.get("plotly_chart")[0])

        self.assertEqual(barras, total_categorias)


class TesteQualidadeDaExecucao(unittest.TestCase):
    """O painel não deve poluir o terminal de quem o executa."""

    def teste_execucao_nao_emite_aviso_de_copia_do_pandas(self):
        with warnings.catch_warnings(record=True) as capturados:
            warnings.simplefilter("always")
            executar_app(OPCAO_TODAS)

        avisos_de_copia = [
            str(a.message) for a in capturados
            if "SettingWithCopyWarning" in a.category.__name__
        ]
        self.assertEqual(avisos_de_copia, [], "pandas emitiu aviso de cópia")

    def teste_app_executa_sem_levantar_excecao(self):
        app = executar_app(OPCAO_TODAS)
        self.assertEqual(list(app.exception), [])


if __name__ == "__main__":
    unittest.main()
