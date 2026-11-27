import os
import pandas as pd
import matplotlib.pyplot as plt

# 1. Carregamento do arquivo
nome_arquivo = '2026_05_IPHAN_T (2)_corrigido.xlsx'
caminhos_possiveis = [
    nome_arquivo,
    os.path.join(os.path.expanduser('~'), 'Downloads', nome_arquivo),
    os.path.join(os.path.expanduser('~'), 'OneDrive', 'Documents', nome_arquivo)
]
caminho_arquivo = next((p for p in caminhos_possiveis if os.path.exists(p)), nome_arquivo)
df = pd.read_excel(caminho_arquivo, header=1)

# 2. Tratamento das colunas
df.rename(columns={df.columns[1]: 'UF'}, inplace=True)
df['UF'] = df['UF'].astype(str).str.strip().str.upper()

col_abertura = [c for c in df.columns if 'abertura' in str(c).lower()][0]
col_tombamento = [c for c in df.columns if 'tombamento' in str(c).lower()][0]
col_status = [c for c in df.columns if 'Est' in str(c) or 'Portaria' in str(c)][0]

# 3. Filtrar tombados e registros com ambos os anos válidos
df_tombados = df[df[col_status].astype(str).str.strip().str.upper() == 'TOMBADO'].copy()
df_tombados['Ano_Abertura'] = pd.to_numeric(df_tombados[col_abertura], errors='coerce')
df_tombados['Ano_Tombamento'] = pd.to_numeric(df_tombados[col_tombamento], errors='coerce')

validos = df_tombados.dropna(subset=['Ano_Abertura', 'Ano_Tombamento']).copy()

# 4. Cálculo do tempo de espera (em anos)
validos['Tempo_Espera_Anos'] = validos['Ano_Tombamento'] - validos['Ano_Abertura']
# Filtra inconsistências de digitação (valores negativos)
validos = validos[validos['Tempo_Espera_Anos'] >= 0]

# 5. Agrupamento por Estado (UF)
stats_uf = validos.groupby('UF')['Tempo_Espera_Anos'].agg(
    Qtd_Processos='count',
    Media_Anos='mean',
    Mediana_Anos='median',
    Max_Anos='max'
).reset_index().sort_values(by='Media_Anos', ascending=False)

print(stats_uf.to_string(index=False))

# 6. Gráfico com Matplotlib
stats_plot = stats_uf.sort_values(by='Media_Anos', ascending=True)

plt.figure(figsize=(10, 8.5))
barras = plt.barh(stats_plot['UF'], stats_plot['Media_Anos'], color='#e66101', edgecolor='black', alpha=0.85)

for barra in barras:
    w = barra.get_width()
    plt.text(w + 0.5, barra.get_y() + barra.get_height() / 2., f'{w:.1f} anos', ha='left', va='center', fontsize=9, fontweight='bold')

plt.title('Tempo Médio entre Abertura do Processo e Tombamento por Estado (UF)', fontsize=13, fontweight='bold', pad=15)
plt.xlabel('Média de Anos de Espera', fontsize=11, labelpad=10)
plt.ylabel('Estado (UF)', fontsize=11, labelpad=10)
plt.xlim(0, max(stats_plot['Media_Anos']) * 1.15)
plt.grid(axis='x', linestyle='--', alpha=0.6)
plt.tight_layout()

plt.savefig('tempo_tombamento_por_estado.png', dpi=300)
plt.show()