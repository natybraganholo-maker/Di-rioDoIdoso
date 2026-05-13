# 📓 DiárioDoIdoso

Histórico diário de saúde para cuidadores de idosos — com análise de dados usando pandas.

## O problema

Quando um idoso passa mal ou precisa de internação, o médico sempre pergunta: "como estava o apetite? dormia bem? relatou dor?" — e o cuidador quase nunca tem respostas precisas. O DiárioDoIdoso cria um histórico estruturado que transforma observações diárias em dados reais, úteis para decisões médicas.

## O que o app faz

- Registro diário de humor, apetite, mobilidade, sono e dor (escalas validadas)
- Relatório semanal com médias, melhor e pior dia
- Análise de tendências com alertas automáticos (sono baixo, dor crescente, humor em queda)
- Gráfico de barras no terminal para visualizar evolução
- Exportação em CSV — abre no Excel, compartilhável com médico

## Como rodar

```bash
git clone https://github.com/natybraganholo-maker/diariodoidoso.git
cd diariodoidoso
pip install pandas
python main.py
```

## Estrutura do projeto

```
diariodoidoso/
├── main.py           # Menus e coleta de dados
├── registro.py       # Leitura e escrita com pandas (CSV)
├── relatorio.py      # Relatório semanal e tendências
├── visualizacao.py   # Gráfico no terminal
├── dados/
│   └── diario.csv    # Gerado automaticamente
└── README.md
```

## Conceitos de Python e pandas praticados

| Conceito | Onde aparece |
|---|---|
| `pd.read_csv()` / `to_csv()` | Persistência em `registro.py` |
| `pd.DataFrame` | Estrutura central dos dados |
| `df.mean()`, `min()`, `max()` | Estatísticas em `relatorio.py` |
| `df[condição]` — filtragem | Filtros por data e valor |
| `df.tail(n)` / `head(n)` | Últimos/primeiros N dias |
| `df.iterrows()` | Percorrer linhas em `visualizacao.py` |
| `pd.concat()` | Juntar DataFrames em `registro.py` |
| `pd.to_datetime()` | Conversão de datas |
| `pd.Timedelta` | Cálculo de intervalos de tempo |
| `pd.notna()` | Verificar valores nulos |
| Parâmetros com valor padrão | `dados_ultimos_dias(n_dias=7)` |
| Análise de tendências | Comparar médias de períodos |

## Integração com projetos anteriores

Este é o terceiro projeto de uma série:
- **Projeto 1:** [CuidaCheck](https://github.com/natybraganholo-maker/cuidacheck) — checklist diário
- **Projeto 2:** [MedLembrete](https://github.com/natybraganholo-maker/MedLembrete) — alertas de medicação
- **Projeto 4:** DiárioDoIdoso + interface web (em desenvolvimento)

## Evoluções planejadas

- [ ] Exportar relatório em PDF para o médico
- [ ] Adicionar campo de pressão arterial e glicemia
- [ ] Integração com CuidaCheck (Projeto 1)
- [ ] Interface web com Flask (Projeto 5 — CuidaApp)
