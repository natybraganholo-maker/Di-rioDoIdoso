"""
visualizacao.py — Gráfico de barras no terminal
=================================================
Conceito novo: criar visualizações sem biblioteca gráfica
usando apenas caracteres no terminal.

Isso é mais útil do que parece — em servidores e ambientes
sem interface gráfica, visualização no terminal é a única opção.
"""

from registro import carregar_dados
import pandas as pd


def linha():
    print("─" * 54)


def mostrar_grafico_terminal():
    """
    Exibe um gráfico de barras horizontal do humor dos últimos 14 dias.
    """
    df = carregar_dados()

    print()
    linha()
    print("  📊  GRÁFICO DE HUMOR — ÚLTIMOS 14 DIAS")
    linha()

    if df is None:
        print("\n  Sem dados para exibir.\n")
        linha()
        return

    # Pega os últimos 14 dias
    df_plot = df.tail(14).copy()
    # .copy() cria uma cópia para não modificar o original

    if df_plot.empty:
        print("\n  Sem dados suficientes.\n")
        linha()
        return

    print()
    print("  Humor por dia (escala 1–5):\n")

    # Cores via caracteres: cada nível tem um bloco diferente
    BLOCOS = {
        1: "▓",  # baixo
        2: "▓",
        3: "█",  # médio
        4: "█",
        5: "█",  # alto
    }

    ICONES = {1: "😢", 2: "😟", 3: "😐", 4: "🙂", 5: "😊"}

    for _, row in df_plot.iterrows():
        data_fmt = row["data"].strftime("%d/%m")
        humor = int(row["humor"])
        barra = BLOCOS.get(humor, "█") * (humor * 4)  # cada ponto = 4 chars
        icone = ICONES.get(humor, "")

        # Alinha a data à esquerda com 6 chars, depois a barra
        print(f"  {data_fmt}  {barra:<20} {humor}/5 {icone}")

    # ── Linha de tendência simplificada ──────────────────────
    print()
    media = df_plot["humor"].mean()
    print(f"  Média do período: {media:.1f}/5")

    if len(df_plot) >= 4:
        # Compara primeira metade com segunda metade
        metade = len(df_plot) // 2
        media_inicio = df_plot.head(metade)["humor"].mean()
        media_fim    = df_plot.tail(metade)["humor"].mean()
        diferenca    = media_fim - media_inicio

        if diferenca > 0.3:
            print("  Tendência: ↑ melhorando")
        elif diferenca < -0.3:
            print("  Tendência: ↓ em queda")
        else:
            print("  Tendência: → estável")

    # ── Gráfico de sono ───────────────────────────────────────
    print()
    print("  Sono por dia (horas):\n")

    sono_max = float(df_plot["sono"].max())
    if sono_max == 0:
        sono_max = 12

    for _, row in df_plot.iterrows():
        data_fmt = row["data"].strftime("%d/%m")
        sono = float(row["sono"])

        # Normaliza a barra em relação ao máximo do período
        tamanho = int((sono / max(sono_max, 1)) * 20)
        barra = "─" * tamanho

        # Marca em vermelho (com asterisco) se abaixo de 6h
        alerta = " ⚠" if sono < 6 else ""
        print(f"  {data_fmt}  {barra:<20} {sono:.0f}h{alerta}")

    print()
    linha()
