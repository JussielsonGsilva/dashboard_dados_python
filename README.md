# 📊 Dashboard de Análise de Vendas  
### Desenvolvido com Python, Pandas, Plotly e Streamlit

Este projeto apresenta um **dashboard interativo** para análise de dados de vendas, ideal para portfólio e demonstração de habilidades em **Python para Data Analysis** e **Data Visualization**.

O painel permite explorar dados de vendas por categoria, produto, receita, tendências ao longo do tempo e muito mais — tudo de forma dinâmica e intuitiva.

---

## 🚀 Tecnologias Utilizadas

- **Python 3**
- **Pandas** — Manipulação e análise de dados  
- **Plotly Express** — Gráficos interativos  
- **Streamlit** — Criação do dashboard  
- **CSV** — Fonte de dados  

---

## 📁 Estrutura do Projeto

dashboard_dados_python/
│
├── data/
│   └── vendas.csv
│
├── src/
│   └── app.py
│
└── README.md
---

## 📊 Funcionalidades do Dashboard

### 🔎 **1. Filtro por Categoria**
Permite selecionar uma categoria e visualizar dados filtrados em tempo real.
A opção **"Todas as categorias"** é o padrão ao abrir o painel — é ela que
permite comparar as categorias entre si nos indicadores e nos gráficos.

### 📄 **2. Aba “Dados”**
- Visualização dos dados filtrados  
- Quantidade de linhas e colunas  
- Tipos de dados  
- Valores únicos por coluna  
- Informações gerais da base  

### 📊 **3. Aba “Análises”**
- Produto mais vendido  
- Categoria mais vendida  
- Receita total  
- Ticket médio — receita dividida pelo número de vendas  
- Receita por produto (tabela)  

### 📈 **4. Aba “Gráficos”**
Inclui gráficos interativos:

- Gráfico de barras — Vendas por categoria  
- Gráfico de barras — Vendas por produto  
- Gráfico de pizza — Participação por produto  
- Gráfico de linha — Evolução das vendas ao longo do tempo  

---

## 🧠 Insights Possíveis

- Identificar produtos mais vendidos  
- Avaliar quais categorias têm melhor desempenho  
- Analisar receita total e por produto  
- Observar tendências de vendas ao longo do tempo  
- Explorar padrões e oportunidades de negócio  

📌 Sobre o Autor
Projeto desenvolvido por Jussielson, com foco em:
Análise de dados
Visualização interativa
Construção de dashboards profissionais
Portfólio para oportunidades na área de dados

---

## Hooks do Git

O repositório traz um hook de `pre-commit` em `.githooks/` que aborta o commit se
`.env` ou arquivos de backup (`.bak`, `.old`, `.orig`, `~`) entrarem no stage.

Ative uma vez após clonar:

```bash
git config core.hooksPath .githooks
```

A configuração é local a cada clone — o Git não permite que um repositório ative
hooks sozinho, justamente para que baixar um projeto não execute código na sua
máquina sem você pedir.

O `.gitignore` já evita o acidente comum, mas não protege contra um `git add -f`
distraído. E vale lembrar que ele **não** deixa de rastrear arquivo que já foi
commitado antes de constar na lista: para isso é preciso `git rm --cached`.

---
