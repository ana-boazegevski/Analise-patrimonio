import os
import pandas as pd
import matplotlib.pyplot as plt

# -------------------------------------------------------------
# 1. DEFINIÇÃO DO ARQUIVO
# -------------------------------------------------------------
# Procura o arquivo na pasta atual ou em Downloads
nome_arquivo = '2026_05_IPHAN_T (2)_corrigido.xlsx'
caminhos_possiveis = [
    nome_arquivo,
    os.path.join(os.path.expanduser('~'), 'Downloads', nome_arquivo),
    os.path.join(os.path.expanduser('~'), 'OneDrive', 'Documents', nome_arquivo)
]

caminho_arquivo = None
for caminho in caminhos_possiveis:
    if os.path.exists(caminho):
        caminho_arquivo = caminho
        break

if not caminho_arquivo:
    caminho_arquivo = nome_arquivo  # Fallback para o nome direto caso esteja no mesmo diretório

print(f"Lendo arquivo: {caminho_arquivo}")

# -------------------------------------------------------------
# 2. CARREGAMENTO E TRATAMENTO DOS DADOS
# -------------------------------------------------------------
# Na planilha do IPHAN, a linha 0 contém categorias gerais e
# a linha 1 (header=1) contém os nomes reais das colunas.
df = pd.read_excel(caminho_arquivo, header=1)

# A coluna de UF (Estado) está na 2ª coluna (índice 1) e pode estar com nome em branco
coluna_uf = df.columns[1]
df.rename(columns={coluna_uf: 'UF'}, inplace=True)

# Limpar espaços em branco e padronizar UF em maiúsculas
df['UF'] = df['UF'].astype(str).str.strip().str.upper()

# -------------------------------------------------------------
# 3. FILTRAGEM DE PATRIMÔNIOS TOMBADOS
# -------------------------------------------------------------
# Localiza a coluna de estágio do processo (ex: 'Estágio da Instrução (Portaria 11/86)')
colunas_estagio = [c for c in df.columns if 'Est' in str(c) or 'Portaria' in str(c)]

if colunas_estagio:
    col_status = colunas_estagio[0]
    # Filtra apenas os processos com status 'TOMBADO'
    # (A planilha também contém processos INDEFERIDOS, EM INSTRUÇÃO, CANCELADOS, etc.)
    df_tombados = df[df[col_status].astype(str).str.strip().str.upper() == 'TOMBADO'].copy()
else:
    # Caso a coluna não seja encontrada, utiliza todos os registros
    df_tombados = df.copy()

# -------------------------------------------------------------
# 4. MAPEAMENTO DE ESTADO (UF) PARA REGIÃO DO BRASIL
# -------------------------------------------------------------
regioes_brasil = {
    'Norte': ['AC', 'AP', 'AM', 'PA', 'RO', 'RR', 'TO'],
    'Nordeste': ['AL', 'BA', 'CE', 'MA', 'PB', 'PE', 'PI', 'RN', 'SE'],
    'Centro-Oeste': ['DF', 'GO', 'MT', 'MS'],
    'Sudeste': ['ES', 'MG', 'RJ', 'SP'],
    'Sul': ['PR', 'RS', 'SC']
}

# Criar dicionário reverso: {'SP': 'Sudeste', 'RJ': 'Sudeste', ...}
uf_para_regiao = {uf: reg for reg, ufs in regioes_brasil.items() for uf in ufs}

# Aplicar o mapeamento
df_tombados['Regiao'] = df_tombados['UF'].map(uf_para_regiao)

# Contar a quantidade por região
contagem_regiao = df_tombados['Regiao'].value_counts()

print("\n--- Quantidade de Patrimônios Tombados por Região ---")
print(contagem_regiao)

# -------------------------------------------------------------
# 5. GERAR GRÁFICO COM MATPLOTLIB
# -------------------------------------------------------------
plt.figure(figsize=(9, 5.5))

cores = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd']
barras = plt.bar(contagem_regiao.index, contagem_regiao.values, color='#2c7bb6', edgecolor='black', alpha=0.85)

# Adicionar os valores numéricos em cima de cada barra
for barra in barras:
    altura = barra.get_height()
    plt.text(
        barra.get_x() + barra.get_width() / 2.0,
        altura + 8,
        f'{int(altura)}',
        ha='center',
        va='bottom',
        fontsize=11,
        fontweight='bold'
    )

# Títulos e formatação
plt.title('Quantidade de Patrimônios Tombados pelo IPHAN por Região', fontsize=14, fontweight='bold', pad=15)
plt.xlabel('Região', fontsize=12, labelpad=10)
plt.ylabel('Quantidade de Tombamentos', fontsize=12, labelpad=10)
plt.ylim(0, max(contagem_regiao.values) * 1.15)
plt.grid(axis='y', linestyle='--', alpha=0.7)
plt.tight_layout()

# Salvar gráfico em imagem e exibir
plt.savefig('patrimonios_por_regiao.png', dpi=300)
print("\nGráfico salvo com sucesso como 'patrimonios_por_regiao.png'!")
plt.show()
