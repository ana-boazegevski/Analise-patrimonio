import os
import pandas as pd
import matplotlib.pyplot as plt

# 1. Carregar planilha
nome_arquivo = '2026_05_IPHAN_T (2)_corrigido.xlsx'
caminhos = [
    nome_arquivo,
    os.path.join(os.path.expanduser('~'), 'Downloads', nome_arquivo),
    os.path.join(os.path.expanduser('~'), 'OneDrive', 'Documents', nome_arquivo)
]
caminho = next((p for p in caminhos if os.path.exists(p)), nome_arquivo)
df = pd.read_excel(caminho, header=1)

# 2. Tratar UF e mapear Regiões
df.rename(columns={df.columns[1]: 'UF'}, inplace=True)
df['UF'] = df['UF'].astype(str).str.strip().str.upper()

regioes_brasil = {
    'Norte': ['AC', 'AP', 'AM', 'PA', 'RO', 'RR', 'TO'],
    'Nordeste': ['AL', 'BA', 'CE', 'MA', 'PB', 'PE', 'PI', 'RN', 'SE'],
    'Centro-Oeste': ['DF', 'GO', 'MT', 'MS'],
    'Sudeste': ['ES', 'MG', 'RJ', 'SP'],
    'Sul': ['PR', 'RS', 'SC']
}
uf_para_regiao = {uf: reg for reg, ufs in regioes_brasil.items() for uf in ufs}
df['Regiao'] = df['UF'].map(uf_para_regiao)

# 3. Filtrar tombados e limpar coluna de Grupo Atribuído
col_status = [c for c in df.columns if 'Est' in str(c) or 'Portaria' in str(c)][0]
col_grupo = [c for c in df.columns if 'grupo' in str(c).lower() and 'original' not in str(c).lower()][0]

df_tombados = df[df[col_status].astype(str).str.strip().str.upper() == 'TOMBADO'].copy()

# Padronizar strings e corrigir pequenos erros tipográficos
df_tombados['Grupo'] = df_tombados[col_grupo].astype(str).str.strip()
df_tombados['Grupo'] = df_tombados['Grupo'].replace({
    '\\nelite, afro': 'elite, afro',
    '\nelite, afro': 'elite, afro',
    'indigena, elite': 'elite, indigena',
    'imigrantes, comunidade tradicional': 'imigrante, comunidade tradicional',
    'serm categoria': 'sem categoria'
})

# Filtrar apenas registros com grupo informado
df_validos = df_tombados[df_tombados['Grupo'] != 'nan'].copy()

# 4. Tabela cruzada com porcentagens normalizadas pelas linhas (Regiões)
tabela_pct = pd.crosstab(
    df_validos['Regiao'],
    df_validos['Grupo'],
    normalize='index'
) * 100

print("\n--- PORCENTAGEM DE GRUPO ATRIBUÍDO POR REGIÃO (%) ---")
print(tabela_pct.round(2))

# 5. Gráfico de Barras Empilhadas
top_grupos = ['elite', 'imigrante', 'elite, afro', 'elite, indigena', 'afro', 'indigena', 'comunidade tradicional']
outros_grupos = [c for c in tabela_pct.columns if c not in top_grupos]

df_plot = tabela_pct[top_grupos].copy()
if outros_grupos:
    df_plot['Outros'] = tabela_pct[outros_grupos].sum(axis=1)

ax = df_plot.plot(
    kind='barh',
    stacked=True,
    figsize=(12, 6.5),
    colormap='tab20',
    edgecolor='black',
    alpha=0.9
)

plt.title('Distribuição Percentual de Grupos Atribuídos por Região (%)', fontsize=14, fontweight='bold', pad=15)
plt.xlabel('Porcentagem (%) dentro da Região', fontsize=11, labelpad=10)
plt.ylabel('Região', fontsize=11, labelpad=10)
plt.xlim(0, 100)
plt.legend(title='Grupo Atribuído', bbox_to_anchor=(1.02, 1), loc='upper left', frameon=True)
plt.tight_layout()

plt.savefig('porcentagem_grupo_por_regiao.png', dpi=300)
plt.show()