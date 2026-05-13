"""
registro.py — Persistência de dados com pandas
================================================
Conceito central deste projeto: pandas DataFrame

O que é um DataFrame:
- Pense como uma planilha Excel dentro do Python
- Tem linhas (cada dia é uma linha) e colunas (humor, sono, dor...)
- Permite fazer cálculos, filtros e análises com poucas linhas de código

Por que CSV e não JSON aqui?
- Os dados são tabulares (mesmas colunas todo dia)
- CSV é o formato natural para dados tabulares
- Pandas lê e escreve CSV nativamente
- Médico/família pode abrir no Excel sem instalar nada
"""

import pandas as pd
import os
from datetime import datetime

PASTA_DADOS = os.path.join(os.path.dirname(__file__), "dados")
ARQUIVO_CSV = os.path.join(PASTA_DADOS, "diario.csv")

# Colunas do CSV — a ordem importa
COLUNAS = ["data", "humor", "apetite", "mobilidade", "sono", "dor", "observacao"]


def garantir_pasta():
    if not os.path.exists(PASTA_DADOS):
        os.makedirs(PASTA_DADOS)


def carregar_dados():
    """
    Lê o arquivo CSV e retorna um DataFrame pandas.

    DataFrame é como uma tabela:
    
    data        humor  apetite  mobilidade  sono  dor  observacao
    2024-01-15  4      3        3           7.0   0    Dia tranquilo
    2024-01-16  3      2        3           5.5   1    Reclamou de dor

    Retorna None se não houver dados.
    """
    garantir_pasta()

    if not os.path.exists(ARQUIVO_CSV):
        return None

    try:
        # pd.read_csv() lê o arquivo e cria um DataFrame automaticamente
        df = pd.read_csv(ARQUIVO_CSV, encoding="utf-8-sig")

        if df.empty:
            return None

        # Converte a coluna data para tipo datetime do pandas
        # Isso permite filtrar por data, calcular diferenças etc.
        df["data"] = pd.to_datetime(df["data"])

        return df

    except Exception as e:
        print(f"  ⚠  Erro ao carregar dados: {e}")
        return None


def registrar_dia(dados):
    """
    Adiciona um novo registro ao CSV.

    Se já existir registro para a data, substitui.

    Parâmetros:
        dados: dicionário com as métricas do dia
    """
    garantir_pasta()

    # Converte o dicionário em um DataFrame de uma linha
    # pd.DataFrame([dados]) cria tabela com uma linha
    nova_linha = pd.DataFrame([dados], columns=COLUNAS)

    if os.path.exists(ARQUIVO_CSV):
        # Carrega dados existentes
        df_existente = pd.read_csv(ARQUIVO_CSV, encoding="utf-8-sig")

        # Remove linha com a mesma data se existir
        # df[condição] filtra linhas onde a condição é verdadeira
        df_existente = df_existente[df_existente["data"] != dados["data"]]

        # Concatena (junta) os dados existentes com a nova linha
        # pd.concat() é como empilhar duas tabelas verticalmente
        df_final = pd.concat([df_existente, nova_linha], ignore_index=True)

    else:
        # Primeiro registro — o DataFrame é a nova linha só
        df_final = nova_linha

    # Ordena por data (mais antigo primeiro)
    df_final = df_final.sort_values("data")
    # sort_values() ordena as linhas por uma coluna

    # Salva de volta no CSV
    df_final.to_csv(ARQUIVO_CSV, index=False, encoding="utf-8-sig")


def registro_existe(data_str):
    """
    Verifica se já há registro para uma data específica.

    Parâmetros:
        data_str: string no formato "YYYY-MM-DD"

    Retorna True ou False.
    """
    df = carregar_dados()

    if df is None:
        return False

    # Converte data_str para o mesmo tipo que está no DataFrame
    data_busca = pd.to_datetime(data_str)

    # Verifica se alguma linha tem essa data
    # .any() retorna True se pelo menos um valor for True
    return (df["data"] == data_busca).any()


def dados_ultimos_dias(n_dias=7):
    """
    Retorna apenas os dados dos últimos N dias.

    Parâmetros:
        n_dias: quantos dias atrás incluir (padrão: 7)

    Retorna DataFrame filtrado ou None.
    """
    df = carregar_dados()

    if df is None:
        return None

    # pd.Timestamp.now() é a data/hora atual no formato pandas
    # pd.Timedelta(days=n) é uma duração em dias
    data_limite = pd.Timestamp.now() - pd.Timedelta(days=n_dias)

    # Filtra linhas onde a data é maior que o limite
    df_filtrado = df[df["data"] >= data_limite]

    return df_filtrado if not df_filtrado.empty else None
