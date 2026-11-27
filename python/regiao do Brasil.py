import os
import pandas as pd
import matplotlib.pyplot as plt

# 1. Localização e leitura do arquivo
nome_arquivo = '2026_05_IPHAN_T (2)_corrigido.xlsx'
caminhos_possiveis = [
    nome_arquivo,
    os.path.join(os.path.expanduser('~'), 'Downloads', nome_arquivo),
    os.path.join(os.path.expanduser('~'), 'OneDrive', 'Documents', nome_arquivo)
]

caminho_arquivo = next((p for p in caminhos_possiveis if os.path.exists(p)), nome_arquivo)
df = pd.read_excel(caminho_arquivo, header=1)

# 2. Tratamento da coluna de UF (Estado)
df.rename(columns={df.columns[1]: 'UF'}, inplace=True)
df['UF'] = df['UF'].astype(str).str.strip().str.upper()

# 3. Filtrar apenas patrimônios TOMBADOS
colunas_status = [c for c in df.columns if 'Est' in str(c) or 'Portaria' in str(c)]
if colunas_status:
    col_status = colunas_status[0]
    df_tombados = df[df[col_status].astype(str).str.strip().str.upper() == 'TOMBADO'].copy()
else:
    df_tombados = df.copy()

# 4. Mapeamento de UF para as Regiões do Brasil
regioes_brasil = {
    'Norte': ['AC', 'AP', 'AM', 'PA', 'RO', 'RR', 'TO'],
    'Nordeste': ['AL', 'BA', 'CE', 'MA', 'PB', 'PE', 'PI', 'RN', 'SE'],
    'Centro-Oeste': ['DF', 'GO', 'MT', 'MS'],
    'Sudeste': ['ES', 'MG', 'RJ', 'SP'],
    'Sul': ['PR', 'RS', 'SC']
}
uf_para_regiao = {uf: reg for reg, ufs in regioes_brasil.items() for uf in ufs}
df_tombados['Regiao'] = df_tombados['UF'].map(uf_para_regiao)

# ------------------------------------------------------------------
# 5. CRIAÇÃO DAS TABELAS
# ------------------------------------------------------------------
# Tabela 1: Contagem por Região
tabela_regiao = df_tombados['Regiao'].value_counts().reset_index()
tabela_regiao.columns = ['Região', 'Total de Tombamentos']

# Tabela 2: Contagem por Estado (Ranking)
tabela_estado = df_tombados['UF'].value_counts().reset_index()
tabela_estado.columns = ['UF', 'Total de Tombamentos']
tabela_estado['Região'] = tabela_estado['UF'].map(uf_para_regiao)

print("\n=== TABELA POR REGIÃO ===")
print(tabela_regiao.to_string(index=False))

print("\n=== TABELA POR ESTADO (UF) ===")
print(tabela_estado.to_string(index=False))

# ------------------------------------------------------------------
# 6. GRÁFICOS COM MATPLOTLIB (LADO A LADO)
# ------------------------------------------------------------------
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7), gridspec_kw={'width_ratios': [1, 1.3]})

# Gráfico 1: Barras Verticais por Região
contagem_regiao = df_tombados['Regiao'].value_counts()
barras1 = ax1.bar(contagem_regiao.index, contagem_regiao.values, color='#2c7bb6', edgecolor='black', alpha=0.85)
for b in barras1:
    h = b.get_height()
    ax1.text(b.get_x() + b.get_width() / 2., h + 8, f'{int(h)}', ha='center', va='bottom', fontweight='bold', fontsize=10)

ax1.set_title('Patrimônios Tombados por Região', fontsize=13, fontweight='bold', pad=12)
ax1.set_ylabel('Quantidade de Tombamentos', fontsize=11)
ax1.set_ylim(0, max(contagem_regiao.values) * 1.15)
ax1.grid(axis='y', linestyle='--', alpha=0.6)

# Gráfico 2: Barras Horizontais por Estado
contagem_uf = df_tombados['UF'].value_counts().sort_values(ascending=True)
barras2 = ax2.barh(contagem_uf.index, contagem_uf.values, color='#3182bd', edgecolor='black', alpha=0.85)
for b in barras2:
    w = b.get_width()
    ax2.text(w + 3, b.get_y() + b.get_height() / 2., f'{int(w)}', ha='left', va='center', fontsize=9, fontweight='bold')

ax2.set_title('Patrimônios Tombados por Estado (UF)', fontsize=13, fontweight='bold', pad=12)
ax2.set_xlabel('Quantidade de Tombamentos', fontsize=11)
ax2.set_xlim(0, max(contagem_uf.values) * 1.12)
ax2.grid(axis='x', linestyle='--', alpha=0.6)

plt.tight_layout()
plt.savefig('patrimonios_regiao_e_estado.png', dpi=300)
plt.show()