"""
Análise de Churn e Retenção de Clientes — e-commerce fictício
=========================================================================

O que este script faz (em português, passo a passo):
1. Carrega a base `clientes_ecommerce.xlsx` (1.000 clientes, base fictícia/simulada).
2. Calcula os números que aparecem no README:
   - total de clientes, quantidade de cancelamentos e taxa de churn;
   - prejuízo mensal (MRR perdido) dos clientes que cancelaram;
   - satisfação média de quem ficou vs. quem cancelou;
   - tempo médio de contrato de quem ficou vs. quem cancelou;
   - taxa de churn por faixa de tempo de contrato e por nota de satisfação.
3. Gera o gráfico `grafico_impacto_financeiro.png` (faturamento de ativos vs. prejuízo).

Como rodar:
    pip install pandas matplotlib seaborn openpyxl
    python analise_churn.py

O script precisa estar na mesma pasta que `clientes_ecommerce.xlsx`.
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# ---------------------------------------------------------------------------
# 1. Carregar a base de dados
# ---------------------------------------------------------------------------
# Colunas da base (8 colunas, 1.000 linhas, sem valores nulos):
#   ID_Cliente, Idade, Tempo_Contrato_Meses, Valor_Mensal, Total_Gasto,
#   Score_Satisfacao (1 a 5), Meses_Sem_Comprar, Churn ('Sim' ou 'Nao')
df = pd.read_excel('clientes_ecommerce.xlsx')

# ---------------------------------------------------------------------------
# 2. Diagnóstico geral: total de clientes, cancelamentos e taxa de churn
# ---------------------------------------------------------------------------
# Taxa de churn = clientes que cancelaram / total de clientes.
# É a métrica principal do projeto: quantos, de cada 100 clientes, saíram.
total_clientes = len(df)
cancelamentos = (df['Churn'] == 'Sim').sum()
clientes_ativos = (df['Churn'] == 'Nao').sum()
taxa_churn = cancelamentos / total_clientes * 100

print(f'Total de clientes: {total_clientes}')
print(f'Clientes ativos: {clientes_ativos}')
print(f'Cancelamentos: {cancelamentos}')
print(f'Taxa de churn: {taxa_churn:.2f}%')

# ---------------------------------------------------------------------------
# 3. Impacto financeiro: quanto de receita mensal foi perdido com o churn
# ---------------------------------------------------------------------------
# Somamos o Valor_Mensal de cada grupo. O grupo 'Sim' é o dinheiro que a
# empresa deixa de receber todo mês (perda de MRR). O grupo 'Nao' é o
# faturamento mensal que continua entrando com os clientes ativos.
faturamento_status = df.groupby('Churn')['Valor_Mensal'].sum().reset_index()
faturamento_status['Churn'] = faturamento_status['Churn'].map(
    {'Nao': 'Clientes Ativos', 'Sim': 'Prejuízo (Churn)'}
)
prejuizo_mensal = df.loc[df['Churn'] == 'Sim', 'Valor_Mensal'].sum()
faturamento_ativos = df.loc[df['Churn'] == 'Nao', 'Valor_Mensal'].sum()

print(f'Faturamento mensal (ativos): R$ {faturamento_ativos:,.2f}')
print(f'Prejuízo mensal (churn): R$ {prejuizo_mensal:,.2f}')
print(f'Prejuízo anualizado: R$ {prejuizo_mensal * 12:,.2f}')

# ---------------------------------------------------------------------------
# 4. Fator de satisfação: quem cancelou estava insatisfeito?
# ---------------------------------------------------------------------------
# Média do Score_Satisfacao (escala de 1 a 5) separada por status.
# Se quem cancelou tem nota bem menor que quem ficou, a insatisfação é um
# gargalo: o problema está na jornada de atendimento ou no uso do produto.
satisfacao_por_status = df.groupby('Churn')['Score_Satisfacao'].mean()
satisfacao_ativos = satisfacao_por_status['Nao']
satisfacao_cancelados = satisfacao_por_status['Sim']

print(f'Satisfação média (ativos): {satisfacao_ativos:.2f} de 5')
print(f'Satisfação média (cancelados): {satisfacao_cancelados:.2f} de 5')

# Churn por nota de satisfação: mostra em qual nota o cancelamento dispara.
churn_por_score = df.groupby('Score_Satisfacao').agg(
    clientes=('Churn', 'size'),
    cancelamentos=('Churn', lambda x: (x == 'Sim').sum()),
)
churn_por_score['taxa_churn_%'] = (
    churn_por_score['cancelamentos'] / churn_por_score['clientes'] * 100
)
print('\nChurn por nota de satisfação:')
print(churn_por_score.round(2).to_string())

# ---------------------------------------------------------------------------
# 5. Tempo de contrato: o churn é mais severo em clientes mais novos?
# ---------------------------------------------------------------------------
# Média de Tempo_Contrato_Meses por status e taxa de churn por faixa de
# tempo. Se clientes novos cancelam mais, a retenção precisa agir cedo.
tempo_por_status = df.groupby('Churn')['Tempo_Contrato_Meses'].mean()
tempo_cancelados = tempo_por_status['Sim']
tempo_ativos = tempo_por_status['Nao']

print(f'\nTempo médio de contrato (ativos): {tempo_ativos:.1f} meses')
print(f'Tempo médio de contrato (cancelados): {tempo_cancelados:.1f} meses')
print(f'Tempo médio de contrato (geral): {df["Tempo_Contrato_Meses"].mean():.1f} meses')

faixas = pd.cut(
    df['Tempo_Contrato_Meses'],
    bins=[0, 12, 24, 36, 48, 60],
    labels=['1-12 meses', '13-24 meses', '25-36 meses', '37-48 meses', '49-60 meses'],
)
churn_por_tempo = df.groupby(faixas, observed=True).agg(
    clientes=('Churn', 'size'),
    cancelamentos=('Churn', lambda x: (x == 'Sim').sum()),
)
churn_por_tempo['taxa_churn_%'] = (
    churn_por_tempo['cancelamentos'] / churn_por_tempo['clientes'] * 100
)
print('\nChurn por faixa de tempo de contrato:')
print(churn_por_tempo.round(2).to_string())

# ---------------------------------------------------------------------------
# 6. Gráfico: impacto financeiro mensal (retenção vs. cancelamento)
# ---------------------------------------------------------------------------
plt.figure(figsize=(8, 6))
sns.set_theme(style='whitegrid')

grafico = sns.barplot(
    x='Churn',
    y='Valor_Mensal',
    hue='Churn',
    data=faturamento_status,
    palette=['#2ecc71', '#e74c3c'],
    legend=False,
)

plt.title('Impacto Financeiro Mensal: Retenção vs Cancelamento', fontsize=14, fontweight='bold', pad=15)
plt.xlabel('Status do Cliente', fontsize=12)
plt.ylabel('Receita Recorrente Mensal (R$)', fontsize=12)

for p in grafico.patches:
    grafico.annotate(
        f"R$ {p.get_height():,.2f}",
        (p.get_x() + p.get_width() / 2., p.get_height()),
        ha='center', va='center',
        xytext=(0, 9),
        textcoords='offset points',
        fontsize=11, fontweight='bold',
    )

plt.tight_layout()

# Salva o gráfico direto como imagem (sem abrir janela para travar).
plt.savefig('grafico_impacto_financeiro.png', dpi=300)
print("\nSucesso! O gráfico foi gerado e salvo como a imagem 'grafico_impacto_financeiro.png' na sua pasta!")
