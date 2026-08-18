# SystemGV

Sistema web desenvolvido com **Django** e **Django REST Framework**, estruturado para demonstrar práticas de desenvolvimento backend, autenticação e integração com banco de dados relacional.

## Tecnologias

- Python
- Django
- Django REST Framework
- JWT (Simple JWT)
- PostgreSQL
- django-filter
- django-cors-headers
- Gunicorn

## Estrutura do projeto

```text
systemGV/
├── accounts/
├── core/
├── frontend/
├── static/
├── media/
├── manage.py
├── requirements.txt
└── .env.example
```

## Configuração

Clone o repositório e crie um ambiente virtual:

```bash
git clone https://github.com/bruno-lzads/systemGV.git
cd systemGV
python -m venv .venv
```

Instale as dependências:

```bash
pip install -r requirements.txt
```

Crie o arquivo `.env` a partir do `.env.example`, configure as variáveis necessárias e execute:

```bash
python manage.py migrate
python manage.py runserver
```

## Objetivo

Este projeto faz parte do meu portfólio de desenvolvimento backend com Python e demonstra a construção e organização de uma aplicação Django com API REST, autenticação e persistência de dados.

## Autor

**Bruno Luiz** — [GitHub](https://github.com/bruno-lzads)
