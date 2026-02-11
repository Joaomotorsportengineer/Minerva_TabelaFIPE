# Minerva - Consulta Tabela FIPE

Sistema de consulta de preços de veículos conforme a [Tabela FIPE](https://veiculos.fipe.org.br), alinhado ao [planejamento de software](https://joaomotorsportengineer.github.io/).

## Requisitos

- Python 3.10+
- pip

## Instalação

```bash
cd Minerva_TabelaFIPE
pip install -r requirements.txt
```

## Executar

No terminal (PowerShell ou CMD), use o módulo Python para garantir que o Streamlit do seu ambiente seja encontrado:

```bash
python -m streamlit run app.py
```

Se preferir usar só `streamlit run app.py`, inclua na variável PATH a pasta **Scripts** do seu Python (ex.: `...\Python313\Scripts` ou `...\AppData\Roaming\Python\Python313\Scripts`).

A interface abre no navegador com a consulta de carros/utilitários (marca → modelo → ano modelo → PESQUISAR), no estilo do site oficial da FIPE.

## Estrutura (Technical Design)

```
Minerva_TabelaFIPE/
├── app.py              # Ponto de entrada (streamlit run app.py)
├── requirements.txt
├── config/             # Configurações
├── services/           # Serviços (FipeService = API Parallelum)
│   └── fipe_service.py
└── README.md
```

A API utilizada é a [Parallelum FIPE API](https://deividfortuna.github.io/fipe/) (uso gratuito, sem chave para limite básico).

## Armazenamento de consultas

O requisito de armazenar dados da consulta para análise está previsto: ao integrar o banco de dados, use a tabela **Consulta** e chame o repositório no fluxo do botão PESQUISAR (ver comentário em `app.py`).
