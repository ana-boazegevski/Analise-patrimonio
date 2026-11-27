import os
import re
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

# 2. Filtrar apenas tombados
df.rename(columns={df.columns[1]: 'UF'}, inplace=True)
df['UF'] = df['UF'].astype(str).str.strip().str.upper()

col_status = [c for c in df.columns if 'Est' in str(c) or 'Portaria' in str(c)][0]
col_nome = [c for c in df.columns if 'nome' in str(c).lower()][0]
col_class = [c for c in df.columns if 'classifica' in str(c).lower()][0]

df_tombados = df[df[col_status].astype(str).str.strip().str.upper() == 'TOMBADO'].copy()

# 3. Expressão regular com termos arquitetônicos católicos
palavras_chave_catolicas = [
    'igreja', 'catedral', 'capela', 'convento', 'mosteiro', 'basilica', 'basílica',
    'ermida', 'santuario', 'santuário', 'seminario', 'seminário', 'matriz',
    'passo', 'episcopal', 'paroquial', 'franciscano', 'carmelo', 'abadia',
    'oratorio', 'oratório', 'jesuita', 'jesuíta', 'beneditin', 'recolhimento',
    'arcebispal', 'clérigos', 'clerigos'
]

padrao = '|'.join([r'\b' + re.escape(p) for p in palavras_chave_catolicas])
filtro = df_tombados[col_nome].astype(str).str.contains(padrao, case=False, regex=True)

# Desconsiderar igrejas de outras confissões (ex: Luterana e Anglicana)
outras_religioes = df_tombados[col_nome].astype(str).str.contains('luterana|anglicana', case=False, regex=True)
catolicos = df_tombados[filtro & (~outras_religioes)].copy()

print(f"Total de bens católicos identificados: {len(catolicos)}")

# 4. Classificar por tipologia
def classificar_tipo(nome):
    nl = str(nome).lower()
    if 'catedral' in nl or 'basilica' in nl or 'basílica' in nl:
        return 'Catedrais e Basílicas'
    elif 'convento' in nl or 'mosteiro' in nl or 'abadia' in nl or 'carmelo' in nl or 'recolhimento' in nl:
        return 'Conventos, Mosteiros e Recolhimentos'
    elif 'igreja' in nl or 'matriz' in nl:
        return 'Igrejas e Matrizes'
    elif 'capela' in nl or 'ermida' in nl:
        return 'Capelas e Ermidas'
    elif 'santuario' in nl or 'santuário' in nl:
        return 'Santuários'
    elif 'passo' in nl or 'oratorio' in nl or 'oratório' in nl:
        return 'Passos da Paixão e Oratórios'
    elif 'seminario' in nl or 'seminário' in nl or 'episcopal' in nl:
        return 'Seminários e Paços Episcopais'
    else:
        return 'Outros Edifícios Religiosos'

catolicos['Tipo_Religioso'] = catolicos[col_nome].apply(classificar_tipo)
contagem_tipo = catolicos['Tipo_Religioso'].value_counts()
top_estados = catolicos['UF'].value_counts().head(8)

# 5. Gráficos com Matplotlib
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6.5), gridspec_kw={'width_ratios': [1.2, 1]})

# Gráfico 1: Por Tipologia
barras1 = ax1.barh(contagem_tipo.index[::-1], contagem_tipo.values[::-1], color='#8c510a', edgecolor='black', alpha=0.85)
for b in barras1:
    w = b.get_width()
    pct = (w / len(catolicos)) * 100
    ax1.text(w + 3, b.get_y() + b.get_height() / 2., f'{int(w)} ({pct:.1f}%)', ha='left', va='center', fontsize=9, fontweight='bold')

ax1.set_title(f'Patrimônios Católicos por Tipo (Total: {len(catolicos)})', fontsize=13, fontweight='bold', pad=12)
ax1.set_xlabel('Quantidade de Tombamentos', fontsize=11)
ax1.set_xlim(0, max(contagem_tipo.values) * 1.18)
ax1.grid(axis='x', linestyle='--', alpha=0.6)

# Gráfico 2: Top 8 Estados
barras2 = ax2.bar(top_estados.index, top_estados.values, color='#c7eae5', edgecolor='#01665e', linewidth=1.5, alpha=0.9)
for b in barras2:
    h = b.get_height()
    ax2.text(b.get_x() + b.get_width() / 2., h + 2, f'{int(h)}', ha='center', va='bottom', fontsize=10, fontweight='bold')

ax2.set_title('Top 8 Estados com mais Bens Católicos Tombados', fontsize=13, fontweight='bold', pad=12)
ax2.set_ylabel('Quantidade de Bens Tombados', fontsize=11)
ax2.set_ylim(0, max(top_estados.values) * 1.12)
ax2.grid(axis='y', linestyle='--', alpha=0.6)

plt.suptitle('Levantamento de Edifícios Religiosos Católicos no IPHAN', fontsize=15, fontweight='bold', y=0.98)
plt.tight_layout()

plt.savefig('edificios_catolicos_tombados.png', dpi=300)
plt.show()