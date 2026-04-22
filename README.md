# Backend API

Backend em **Django + Django Ninja** com arquitetura modular inspirada em **NestJS**.  
O projeto usa **Docker apenas para o banco de dados** e valida as variáveis de ambiente com `src/config/env.py` no bootstrap da aplicação.

## Pré-requisitos

- Python 3.x
- Docker
- Docker Compose

## Configuração Rápida

### 1. Criar e ativar o ambiente virtual

```bash
python -m venv venv
```

Linux/macOS:

```bash
source venv/bin/activate
```

Windows PowerShell:

```powershell
venv\Scripts\Activate.ps1
```

### 2. Instalar as dependências

```bash
pip install -r requirements.txt
```

### 3. Configurar o `.env`

- Crie o arquivo `.env` na raiz do projeto.
- Use `.env.example` como referência.
- O arquivo `src/config/env.py` valida automaticamente as chaves e interrompe a aplicação se houver configuração inválida.

Exemplo:

```env
NODE_ENV="development"
DEBUG="TRUE"
PORT="8000"
HOST="127.0.0.1"
ALLOWED_HOSTS="127.0.0.1,0.0.0.0,localhost"
CORS_ORIGIN=""
DATABASE_URL="postgresql://docker:docker@localhost:5432/backend-pg"
SECRET_KEY="sua-chave-super-secreta-com-pelo-menos-32-caracteres"
```

## Banco de Dados

Suba o PostgreSQL com Docker:

```bash
docker compose up -d
```

## Execução

### 1. Aplicar migrações

```bash
python manage.py migrate
```

### 2. Iniciar o servidor

```bash
python manage.py runserver
```

Por padrão, a API ficará disponível em:

```text
http://127.0.0.1:8000/api/
```

## Testes

Rodar todos os testes:

```bash
python -m pytest
```

Notas:

- O projeto usa `pytest` com `DJANGO_SETTINGS_MODULE=src.config.settings`.
- A estrutura de testes pode ficar centralizada em um diretório raiz `tests/` ou modularizada dentro de `src/modules/`.
- Atualmente, o projeto já suporta descoberta de arquivos como `tests.py`, `test_*.py` e `*_tests.py`.
