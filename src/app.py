import plotly.express as px
import streamlit as st
import pandas as pd

# Rótulo da opção que desliga o filtro e mostra a base inteira.
# Fica numa constante porque é usado no filtro, na decisão de filtragem
# e nos rótulos dos indicadores.
OPCAO_TODAS = "Todas as categorias"


def carregar_dados():
    """
    Carrega o arquivo CSV contendo os dados de vendas.
    Retorna um DataFrame do pandas.
    """
    df = pd.read_csv("data/vendas.csv")
    return df


def formatar_moeda(valor):
    """
    Formata um valor numérico no padrão monetário brasileiro (R$ 1.234,56).

    O f-string ':,.2f' do Python entrega o padrão americano (1,234.56) —
    vírgula no milhar e ponto no decimal. Com o símbolo "R$" na frente,
    "R$ 23,920.00" é lido como vinte e três reais por um leitor brasileiro.

    A troca é feita por um marcador temporário ("#") porque substituir
    vírgula por ponto e ponto por vírgula em sequência desfaria a primeira
    substituição. Não usa o módulo `locale`: ele depende de pt_BR.UTF-8
    instalado no sistema e altera estado global do processo.

    @param valor  Valor numérico a ser formatado
    @return       Texto no formato 'R$ 1.234,56'
    """
    formatado = f"{valor:,.2f}".replace(",", "#").replace(".", ",").replace("#", ".")
    return f"R$ {formatado}"


def main():
    st.title("Painel de Análise de Dados")
    st.write("Painel profissional em Python com Streamlit.")

    # Carregar dados
    df = carregar_dados()

    # -------------------------------
    # FILTRO — Selecionar Categoria
    # -------------------------------
    # "Todas as categorias" vem primeiro e é o padrão ao abrir o painel.
    # Sem essa opção, os indicadores e o gráfico "por categoria" trabalhariam
    # sempre sobre uma única categoria — a que o próprio usuário escolheu — e
    # não comparariam nada.
    categorias = [OPCAO_TODAS] + sorted(df["categoria"].unique())
    categoria_selecionada = st.selectbox(
        "Selecione uma categoria:", categorias
    )

    # Filtrar o dataframe.
    # O .copy() é obrigatório: sem ele, as colunas criadas adiante seriam
    # gravadas numa fatia do DataFrame original, o que dispara
    # SettingWithCopyWarning e não garante que a escrita aconteça.
    if categoria_selecionada == OPCAO_TODAS:
        df_filtrado = df.copy()
    else:
        df_filtrado = df[df["categoria"] == categoria_selecionada].copy()

    # Criar coluna de receita
    df_filtrado["receita"] = df_filtrado["quantidade"] * df_filtrado["preco"]

    # -------------------------------
    # ABAS DO DASHBOARD
    # -------------------------------
    aba_dados, aba_analise, aba_graficos = st.tabs(
        ["📄 Dados", "📊 Análises", "📈 Gráficos"]
    )

    # -----------------------------------
    # 📄 ABA 1 — DADOS
    # -----------------------------------
    with aba_dados:
        st.subheader("📄 Dados Filtrados")
        st.dataframe(df_filtrado)

        st.subheader("📏 Quantidade de Linhas e Colunas")
        st.write(
            f"{df_filtrado.shape[0]} linhas × {df_filtrado.shape[1]} colunas")

        st.subheader("📘 Informações Gerais da Base")
        st.write(f"**Total de registros na base completa:** {df.shape[0]}")
        st.write(f"**Total de colunas:** {df.shape[1]}")

        st.subheader("📑 Colunas e Tipos de Dados")
        st.dataframe(pd.DataFrame({
            "Coluna": df.columns,
            "Tipo de dado": df.dtypes.astype(str)
        }))

        st.subheader("🔎 Valores Únicos por Coluna")
        valores_unicos = {col: df[col].nunique() for col in df.columns}
        st.dataframe(pd.DataFrame.from_dict(valores_unicos,
                     orient="index", columns=["Valores Únicos"]))

    # -----------------------------------
    # 📊 ABA 2 — ANÁLISES
    # -----------------------------------
    with aba_analise:
        st.subheader("📊 Estatísticas do Dataset")
        st.write(df_filtrado.describe())

        st.subheader("📌 Principais Indicadores")

        # Produto mais vendido
        produto_top = df_filtrado.groupby(
            "produto")["quantidade"].sum().idxmax()
        qtd_produto_top = df_filtrado.groupby(
            "produto")["quantidade"].sum().max()
        st.write(
            f"**Produto mais vendido:** {produto_top} ({qtd_produto_top} unidades)")

        # Categoria mais vendida
        categoria_top = df_filtrado.groupby(
            "categoria")["quantidade"].sum().idxmax()
        qtd_categoria_top = df_filtrado.groupby(
            "categoria")["quantidade"].sum().max()
        st.write(
            f"**Categoria mais vendida:** {categoria_top} ({qtd_categoria_top} unidades)")

        # Receita total — o rótulo acompanha o escopo que está sendo exibido
        receita_total = df_filtrado["receita"].sum()
        escopo = ("da base completa" if categoria_selecionada == OPCAO_TODAS
                  else f"da categoria {categoria_selecionada}")
        st.write(f"**Receita total {escopo}:** {formatar_moeda(receita_total)}")

        # Ticket médio = receita total dividida pelo número de vendas.
        # Não confundir com a média do preço unitário (df["preco"].mean()):
        # aquela ignora a quantidade vendida em cada venda e responde outra
        # pergunta — quanto custa um item, não quanto rende uma venda.
        ticket_medio = receita_total / len(df_filtrado)
        st.write(
            f"**Ticket médio (receita por venda):** {formatar_moeda(ticket_medio)}")

        # Receita por produto
        st.subheader("💰 Receita por Produto")
        df_receita_produto = df_filtrado.groupby(
            "produto")["receita"].sum().reset_index()
        st.dataframe(df_receita_produto)

    # -----------------------------------
    # 📈 ABA 3 — GRÁFICOS
    # -----------------------------------
    with aba_graficos:

        # Gráfico por categoria
        st.subheader("📈 Vendas por Categoria")
        df_categoria = df_filtrado.groupby(
            "categoria")["quantidade"].sum().reset_index()

        fig = px.bar(
            df_categoria,
            x="categoria",
            y="quantidade",
            title="Quantidade de Vendas por Categoria",
            color="categoria",
            text="quantidade"
        )
        st.plotly_chart(fig)

        # Gráfico por produto
        st.subheader("📊 Vendas por Produto")
        df_produto = df_filtrado.groupby(
            "produto")["quantidade"].sum().reset_index()

        fig2 = px.bar(
            df_produto,
            x="produto",
            y="quantidade",
            title="Quantidade de Vendas por Produto",
            color="produto",
            text="quantidade"
        )
        st.plotly_chart(fig2)

        # Gráfico de pizza
        st.subheader("🥧 Participação das Vendas por Produto")
        fig3 = px.pie(
            df_produto,
            names="produto",
            values="quantidade",
            title="Participação (%) das Vendas por Produto",
            hole=0.3
        )
        st.plotly_chart(fig3)

        # Gráfico de linha por data
        df_filtrado["data"] = pd.to_datetime(df_filtrado["data"])
        df_tempo = df_filtrado.groupby(
            "data")["quantidade"].sum().reset_index()

        st.subheader("📈 Evolução das Vendas ao Longo do Tempo")
        fig4 = px.line(
            df_tempo,
            x="data",
            y="quantidade",
            markers=True,
            title="Vendas por Dia"
        )
        st.plotly_chart(fig4)


if __name__ == "__main__":
    main()

# Ativar o Ambiente virtual--> source .venv/bin/activate
# Para desativar o Ambiente--> deactivate
# Para rodar o código dentro da pasta--> streamlit run src/app.py
