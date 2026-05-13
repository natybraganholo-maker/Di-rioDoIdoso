"""
DiárioDoIdoso — Histórico de Saúde com Relatórios
===================================================
Projeto 3 do portfólio: cuidado de idosos

Conceitos NOVOS em relação aos projetos anteriores:
- pandas: biblioteca de análise de dados (a mais pedida em vagas Python)
- DataFrame: tabela de dados do pandas (linhas e colunas)
- CSV: formato de arquivo tabular (abre no Excel também)
- Funções com múltiplos parâmetros e valores padrão
- Análise de tendências: média, mínimo, máximo, sequências
- Módulos organizados por responsabilidade
"""

from datetime import datetime
from registro import registrar_dia, carregar_dados, registro_existe
from relatorio import gerar_relatorio_semanal, mostrar_tendencias
from visualizacao import mostrar_grafico_terminal


# ─── Escalas de avaliação ───────────────────────────────────────────────────
# Cada campo tem uma escala com descrições para guiar o cuidador

ESCALAS = {
    "humor": {
        "label": "Humor do dia",
        "opcoes": {
            1: "Muito agitado / triste",
            2: "Irritado / ansioso",
            3: "Neutro / estável",
            4: "Bem disposto",
            5: "Muito bem / alegre",
        }
    },
    "apetite": {
        "label": "Apetite",
        "opcoes": {
            1: "Recusou comer",
            2: "Comeu muito pouco",
            3: "Comeu o suficiente",
            4: "Comeu bem",
            5: "Excelente apetite",
        }
    },
    "mobilidade": {
        "label": "Mobilidade",
        "opcoes": {
            1: "Acamado / sem movimento",
            2: "Movimento muito limitado",
            3: "Movimento com assistência",
            4: "Movimento quase independente",
            5: "Movimento independente",
        }
    },
    "sono": {
        "label": "Horas de sono (aproximado)",
        "tipo": "numero",    # campo numérico, não escala
        "min": 0,
        "max": 24,
    },
    "dor": {
        "label": "Nível de dor relatado",
        "opcoes": {
            0: "Sem dor",
            1: "Dor leve",
            2: "Dor moderada",
            3: "Dor intensa",
            4: "Dor muito intensa",
            5: "Dor insuportável",
        }
    },
}


# ─── Funções de exibição ────────────────────────────────────────────────────

def linha():
    print("─" * 54)

def cabecalho(titulo):
    print()
    linha()
    print(f"  📓  {titulo}")
    linha()

def menu_principal():
    cabecalho("DiárioDoIdoso — Histórico de Saúde")
    print()
    print("  1.  Registrar dia de hoje")
    print("  2.  Ver relatório semanal")
    print("  3.  Ver tendências e alertas")
    print("  4.  Ver gráfico no terminal")
    print("  5.  Exportar dados (CSV)")
    print("  6.  Sair")
    print()
    linha()

    while True:
        opcao = input("  Escolha [1-6]: ").strip()
        if opcao in ("1", "2", "3", "4", "5", "6"):
            return opcao
        print("  ⚠  Digite um número de 1 a 6.")


# ─── Coleta de dados do dia ─────────────────────────────────────────────────

def coletar_escala(campo, config):
    """
    Exibe as opções de uma escala e coleta a resposta do cuidador.

    Parâmetros:
        campo:  string com o nome do campo (ex: "humor")
        config: dicionário com label e opcoes

    Retorna:
        int com o valor escolhido
    """
    print(f"\n  {config['label']}:")

    opcoes = config["opcoes"]
    for valor, descricao in opcoes.items():
        print(f"    {valor} — {descricao}")

    # Pega os valores válidos como strings para comparar com input
    valores_validos = [str(v) for v in opcoes.keys()]
    valores_str = "/".join(valores_validos)

    while True:
        resposta = input(f"  [{valores_str}]: ").strip()
        if resposta in valores_validos:
            return int(resposta)
        print(f"  ⚠  Digite um número entre {valores_validos[0]} e {valores_validos[-1]}.")


def coletar_numero(campo, config):
    """
    Coleta um valor numérico dentro de um intervalo.

    Parâmetros:
        campo:  nome do campo
        config: dicionário com label, min e max
    """
    minimo = config["min"]
    maximo = config["max"]

    print(f"\n  {config['label']} ({minimo}–{maximo}):")

    while True:
        resposta = input(f"  Valor: ").strip()
        try:
            valor = float(resposta)
            # float() converte string para número decimal
            if minimo <= valor <= maximo:
                return valor
            else:
                print(f"  ⚠  Digite um número entre {minimo} e {maximo}.")
        except ValueError:
            print("  ⚠  Digite apenas números.")


def tela_registrar():
    """
    Tela principal de registro do dia.
    Coleta todas as métricas e observação livre.
    """
    cabecalho("Registro do Dia")

    hoje = datetime.now().strftime("%Y-%m-%d")
    data_fmt = datetime.now().strftime("%d/%m/%Y")

    # Verifica se já existe registro de hoje
    if registro_existe(hoje):
        print(f"\n  ⚠  Já existe registro para hoje ({data_fmt}).")
        confirmar = input("  Substituir? [S/N]: ").strip().upper()
        if confirmar != "S":
            return

    print(f"\n  Registrando: {data_fmt}\n")
    print("  Avalie o estado do familiar hoje:\n")

    dados_coletados = {"data": hoje}

    # Percorre cada campo e coleta conforme o tipo
    for campo, config in ESCALAS.items():
        if config.get("tipo") == "numero":
            valor = coletar_numero(campo, config)
        else:
            valor = coletar_escala(campo, config)
        dados_coletados[campo] = valor

    # Observação livre — campo aberto
    print("\n  Observações do dia (pressione Enter para pular):")
    print("  Ex: caiu ao levantar, recusou banho, visitou médico...")
    obs = input("  ✏  ").strip()
    dados_coletados["observacao"] = obs if obs else None

    # Salva o registro
    registrar_dia(dados_coletados)

    print()
    linha()
    print(f"\n  ✓ Registro de {data_fmt} salvo!\n")
    _mostrar_resumo_registro(dados_coletados)


def _mostrar_resumo_registro(dados):
    """Exibe um resumo rápido do que foi registrado."""
    print("  Resumo:")
    for campo, config in ESCALAS.items():
        valor = dados.get(campo)
        if valor is None:
            continue

        label = config["label"]
        if config.get("tipo") == "numero":
            print(f"  • {label}: {valor}h")
        else:
            descricao = config["opcoes"].get(valor, str(valor))
            print(f"  • {label}: {valor} — {descricao}")

    if dados.get("observacao"):
        print(f"  • Obs: {dados['observacao']}")
    print()


# ─── Exportação CSV ─────────────────────────────────────────────────────────

def exportar_csv():
    """
    Exporta todos os dados para um arquivo CSV.
    CSV pode ser aberto no Excel — útil para compartilhar com médico.

    Conceito: pandas DataFrame → to_csv()
    """
    import pandas as pd

    df = carregar_dados()  # retorna um DataFrame pandas

    if df is None or df.empty:
        print("\n  Sem dados para exportar.\n")
        return

    # Define o nome do arquivo com a data atual
    agora = datetime.now().strftime("%Y%m%d_%H%M")
    nome_arquivo = f"dados/relatorio_{agora}.csv"

    # to_csv() salva o DataFrame como arquivo CSV
    # index=False: não salva o índice automático do pandas como coluna
    df.to_csv(nome_arquivo, index=False, encoding="utf-8-sig")
    # utf-8-sig: garante que acentos aparecem corretamente no Excel

    print(f"\n  ✓ Exportado: {nome_arquivo}")
    print("  Abra no Excel ou Google Sheets para visualizar.\n")


# ─── Ponto de entrada ───────────────────────────────────────────────────────

def main():
    while True:
        opcao = menu_principal()

        if opcao == "1":
            tela_registrar()

        elif opcao == "2":
            gerar_relatorio_semanal()

        elif opcao == "3":
            mostrar_tendencias()

        elif opcao == "4":
            mostrar_grafico_terminal()

        elif opcao == "5":
            exportar_csv()

        elif opcao == "6":
            print("\n  Até logo! Cuide bem. 💙\n")
            break

        input("  [Enter para continuar]")


if __name__ == "__main__":
    main()
