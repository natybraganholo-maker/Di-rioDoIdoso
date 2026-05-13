"""
relatorio.py — Relatórios e análise de tendências
===================================================
Aqui o pandas brilha: com poucas linhas fazemos
cálculos que seriam dezenas de linhas em Python puro.

Conceitos pandas usados:
- df.mean()     → média de uma coluna
- df.min()      → mínimo
- df.max()      → máximo
- df.tail(n)    → últimas N linhas
- df[coluna]    → acessa uma coluna específica
- df.iterrows() → percorre linha por linha
"""

import pandas as pd
from registro import carregar_dados, dados_ultimos_dias
from datetime import datetime


# Nomes amigáveis para cada campo
LABELS = {
    "humor":      "Humor",
    "apetite":    "Apetite",
    "mobilidade": "Mobilidade",
    "sono":       "Sono (h)",
    "dor":        "Dor",
}

# Descrições das escalas para o relatório
DESC_HUMOR = {1: "Muito agitado", 2: "Irritado", 3: "Neutro", 4: "Bem disposto", 5: "Muito bem"}
DESC_DOR   = {0: "Sem dor", 1: "Leve", 2: "Moderada", 3: "Intensa", 4: "Muito intensa", 5: "Insuportável"}


def linha():
    print("─" * 54)


def gerar_relatorio_semanal():
    """
    Relatório completo dos últimos 7 dias com médias e destaques.
    """
    df = dados_ultimos_dias(7)

    print()
    linha()
    print("  📊  RELATÓRIO SEMANAL — ÚLTIMOS 7 DIAS")
    linha()

    if df is None:
        print("\n  Sem dados suficientes.")
        print("  Registre pelo menos um dia para ver o relatório.\n")
        linha()
        return

    n_dias = len(df)
    print(f"\n  Registros encontrados: {n_dias} dia(s)\n")

    # ── Médias da semana ──────────────────────────────────────
    # df[coluna].mean() calcula a média de todos os valores da coluna
    # .round(1) arredonda para 1 casa decimal
    print("  Médias da semana:")
    print()

    medias = {
        "humor":      df["humor"].mean().round(1),
        "apetite":    df["apetite"].mean().round(1),
        "mobilidade": df["mobilidade"].mean().round(1),
        "sono":       df["sono"].mean().round(1),
        "dor":        df["dor"].mean().round(1),
    }

    for campo, media in medias.items():
        label = LABELS[campo]
        barra = _barra_miniatura(media, maximo=5 if campo != "sono" else 12)
        print(f"  {label:<15} {barra}  {media}")

    # ── Melhor e pior dia ─────────────────────────────────────
    print()
    print("  Destaques da semana:")

    # idxmax() retorna o índice da linha com maior valor
    idx_melhor_humor = df["humor"].idxmax()
    idx_pior_humor   = df["humor"].idxmin()

    melhor_data = df.loc[idx_melhor_humor, "data"].strftime("%d/%m")
    pior_data   = df.loc[idx_pior_humor,   "data"].strftime("%d/%m")

    # .loc[índice, coluna] acessa um valor específico pelo índice e coluna
    melhor_humor = int(df.loc[idx_melhor_humor, "humor"])
    pior_humor   = int(df.loc[idx_pior_humor,   "humor"])

    print(f"  🌟  Melhor humor: {melhor_data} (nota {melhor_humor} — {DESC_HUMOR.get(melhor_humor, '')})")
    print(f"  📉  Pior humor:   {pior_data} (nota {pior_humor} — {DESC_HUMOR.get(pior_humor, '')})")

    # ── Sono ──────────────────────────────────────────────────
    sono_min = df["sono"].min()
    sono_max = df["sono"].max()
    print(f"  😴  Sono: mínimo {sono_min}h, máximo {sono_max}h")

    # ── Observações da semana ─────────────────────────────────
    # iterrows() percorre o DataFrame linha por linha
    # Retorna (índice, Series) para cada linha
    obs_semana = [
        (row["data"].strftime("%d/%m"), row["observacao"])
        for _, row in df.iterrows()
        if pd.notna(row["observacao"]) and row["observacao"]
        # pd.notna() verifica se o valor não é NaN (vazio no pandas)
    ]

    if obs_semana:
        print()
        print("  Observações:")
        for data, obs in obs_semana:
            print(f"  {data}  {obs}")

    print()
    linha()


def mostrar_tendencias():
    """
    Analisa tendências e gera alertas automáticos.

    Conceito: comparar médias de períodos diferentes
    para detectar piora ou melhora.
    """
    df = carregar_dados()

    print()
    linha()
    print("  📈  TENDÊNCIAS E ALERTAS")
    linha()

    if df is None or len(df) < 3:
        print("\n  Dados insuficientes para análise de tendências.")
        print("  São necessários pelo menos 3 dias de registros.\n")
        linha()
        return

    alertas = []
    positivos = []

    # ── Sono abaixo do mínimo saudável ────────────────────────
    # Últimos 3 dias com menos de 6h de sono = alerta
    ultimos_3 = df.tail(3)  # tail(n) retorna as últimas N linhas
    sono_baixo = (ultimos_3["sono"] < 6).sum()
    # (df[col] < valor) cria coluna de True/False
    # .sum() conta quantos True existem

    if sono_baixo >= 3:
        alertas.append("⚠  Sono abaixo de 6h nos últimos 3 dias consecutivos")
    elif sono_baixo >= 2:
        alertas.append("⚠  Sono abaixo de 6h em 2 dos últimos 3 dias")

    # ── Dor crescente ─────────────────────────────────────────
    if len(df) >= 3:
        dores_recentes = df.tail(3)["dor"].tolist()
        # tolist() converte coluna pandas para lista Python
        if dores_recentes == sorted(dores_recentes) and dores_recentes[-1] >= 2:
            alertas.append("⚠  Nível de dor aumentando nos últimos 3 dias")

    # ── Humor em queda ────────────────────────────────────────
    if len(df) >= 5:
        media_geral = df["humor"].mean()
        media_recente = df.tail(3)["humor"].mean()

        if media_recente < media_geral - 1:
            alertas.append("⚠  Humor abaixo da média histórica nos últimos dias")
        elif media_recente > media_geral + 0.5:
            positivos.append("✨  Humor acima da média histórica recentemente")

    # ── Apetite baixo persistente ────────────────────────────
    apetite_ruim = (df.tail(3)["apetite"] <= 2).sum()
    if apetite_ruim >= 2:
        alertas.append("⚠  Apetite muito baixo em pelo menos 2 dos últimos 3 dias")

    # ── Mobilidade melhorando ────────────────────────────────
    if len(df) >= 5:
        mob_antiga = df.head(len(df) // 2)["mobilidade"].mean()
        mob_recente = df.tail(len(df) // 2)["mobilidade"].mean()
        if mob_recente > mob_antiga + 0.5:
            positivos.append("✨  Mobilidade melhorando em relação ao início dos registros")

    # ── Exibe resultado ───────────────────────────────────────
    print()

    if alertas:
        print("  Pontos de atenção:\n")
        for alerta in alertas:
            print(f"  {alerta}")
        print()
        print("  Considere comunicar ao médico responsável.")
    else:
        print("  Nenhum alerta crítico nos dados recentes. ✓")

    if positivos:
        print()
        print("  Evoluções positivas:\n")
        for pos in positivos:
            print(f"  {pos}")

    # ── Estatísticas gerais ───────────────────────────────────
    print()
    print(f"  Total de dias registrados: {len(df)}")

    primeiro = df["data"].min().strftime("%d/%m/%Y")
    ultimo   = df["data"].max().strftime("%d/%m/%Y")
    print(f"  Período: {primeiro} até {ultimo}")
    print()
    linha()


def _barra_miniatura(valor, maximo=5, largura=10):
    """
    Gera uma barra de progresso compacta para o relatório.

    Parâmetros:
        valor:   valor atual
        maximo:  valor máximo da escala
        largura: tamanho da barra em caracteres
    """
    preenchido = int((valor / maximo) * largura)
    preenchido = max(0, min(preenchido, largura))  # garante entre 0 e largura
    vazio = largura - preenchido
    return "█" * preenchido + "░" * vazio
