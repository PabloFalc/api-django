# Documento de Arquitetura

## Visão Geral

Este projeto implementa uma API backend em **Django 6** com **Django Ninja** e organização orientada a módulos de domínio. A proposta arquitetural combina a robustez do ecossistema Django com uma experiência de desenvolvimento mais próxima do modelo promovido por frameworks como o **NestJS**: código agrupado por feature, contratos explícitos, roteamento modular e separação gradual de responsabilidades.

Na prática, a base atual já expressa um **hibridismo Django + NestJS** em três frentes:

- **Bootstrap e infraestrutura de aplicação via Django**: ciclo de vida, ORM, migrações, apps e settings.
- **Camada HTTP via Django Ninja**: contratos tipados, serialização baseada em schemas e roteamento orientado a API.
- **Organização por domínio em `modules/`**: cada contexto funcional concentra seus modelos, schemas, rotas e testes.

Além disso, `src/api.py` centraliza a criação da instância `NinjaAPI` e aplica uma decisão importante de ambiente: a documentação interativa e o OpenAPI ficam habilitados apenas fora de produção. Isso reforça a ideia de um bootstrap HTTP centralizado, semelhante a um ponto único de composição de API.

O resultado é uma arquitetura simples, funcional e escalável para um projeto pequeno ou médio, com uma base que já favorece evolução incremental sem exigir uma adoção prematura de padrões mais complexos.

## Filosofia Arquitetural

O projeto adota uma abordagem de **modularização vertical por feature**. Em vez de concentrar toda a aplicação em camadas horizontais grandes e genéricas, a estrutura privilegia contextos de domínio como `cidades` e `territorios`, cada um com seus próprios artefatos.

Essa escolha aproxima o projeto da experiência do NestJS porque:

- reduz o acoplamento entre funcionalidades distintas;
- torna a navegação do código mais previsível;
- facilita testes localizados por módulo;
- cria um caminho natural para introduzir `services`, `repositories` e `controllers/routes` mais finos no futuro.

Ao mesmo tempo, o projeto preserva a robustez do Django ao continuar usando:

- `AppConfig` por módulo;
- ORM nativo;
- sistema de migrações;
- bootstrap padrão via `manage.py`, `asgi.py` e `wsgi.py`.

## Estrutura Atual do Projeto

```text
api/
|-- manage.py
|-- pyproject.toml
|-- pytest.ini
|-- docker-compose.yml
|-- src/
|   |-- api.py
|   |-- config/
|   |   |-- env.py
|   |   |-- settings.py
|   |   |-- urls.py
|   |   |-- asgi.py
|   |   `-- wsgi.py
|   |-- core/
|   |   `-- types/
|   |       |-- http_error_schema.py
|   |       `-- route_entry.py
|   `-- modules/
|       |-- cidades/
|       |   |-- apps.py
|       |   |-- models.py
|       |   |-- schemas.py
|       |   |-- routes.py
|       |   |-- tests.py
|       |   `-- migrations/
|       `-- territorios/
|           |-- apps.py
|           |-- models.py
|           |-- schemas.py
|           |-- routes.py
|           |-- tests.py
|           `-- migrations/
```

## Fluxo Arquitetural da Requisição

```text
Cliente HTTP
   |
   v
src/config/urls.py
   |
   v
src/api.py (NinjaAPI)
   |
   v
RouteEntry + routers dos módulos
   |
   v
src/modules/*/routes.py
   |
   v
ORM do Django + schemas do Ninja
   |
   v
Banco de dados PostgreSQL
```

## `config/`: Configuração Central do Projeto

O diretório `src/config/` concentra o bootstrap da aplicação e os pontos de configuração global.

### Responsabilidades atuais

- `env.py`: leitura e validação antecipada das variáveis de ambiente.
- `settings.py`: configuração principal do Django.
- `urls.py`: composição central das rotas da API.
- `asgi.py` e `wsgi.py`: pontos de entrada de execução.

### Pontos fortes observados

#### Validação antecipada em `env.py`

O arquivo `env.py` é um dos pontos mais alinhados com a proposta arquitetural. Em vez de espalhar chamadas diretas a `os.getenv` ao longo do projeto, a aplicação centraliza a leitura de ambiente em uma classe `Env` e executa validações de consistência logo no bootstrap.

Isso traz benefícios concretos:

- falha rápida quando a configuração está inválida;
- evita subir a aplicação com `SECRET_KEY` insegura;
- impede combinações inconsistentes como `DEBUG=True` em produção;
- documenta implicitamente o contrato de ambiente do sistema.

Exemplos de regras já implementadas:

```python
if NODE_ENV not in ["production", "development", "test"]:
    raise EnvironmentError(...)

if DEBUG and NODE_ENV == "production":
    raise EnvironmentError(...)

if len(SECRET_KEY) < 32:
    raise EnvironmentError(...)
```

Essa estratégia é saudável e deve ser preservada.

#### Registro central de rotas em `urls.py`

O projeto evita inflar `urls.py` com chamadas repetidas a `path(...)` para cada endpoint. Em vez disso, usa uma lista de `RouteEntry` para registrar routers dos módulos no objeto `NinjaAPI`.

Esse padrão é simples, mas importante:

- formaliza o contrato de registro de rotas;
- mantém a composição HTTP centralizada;
- reduz duplicação;
- prepara terreno para descoberta automática ou convenções por módulo.

Exemplo conceitual do padrão atual:

```python
routes: list[RouteEntry] = [cidadesRoute, territoriosRoute]

for route in routes:
    api.add_router(route.prefix, route.router, tags=route.tags)
```

### Aderência e divergência em relação à proposta

**Aderência**

- A configuração está centralizada.
- `env.py` já atua como camada de validação antecipada.
- `urls.py` funciona como ponto único de composição da API.

**Divergência**

- Ainda existe apenas um `settings.py` único. Ele é pequeno e controlado hoje, mas ainda não foi modularizado por responsabilidade.
- Configurações de bibliotecas, banco, segurança, CORS e observabilidade ainda não estão separadas em submódulos como `settings/database.py`, `settings/apps.py` ou `settings/security.py`.
- Existe sinalização de preocupação com CORS em `env.py`, mas essa configuração ainda não aparece materializada em `INSTALLED_APPS`, `MIDDLEWARE` ou políticas explícitas dentro de `settings.py`.

### Direção recomendada

Se o sistema crescer, `config/` pode evoluir para algo como:

```text
src/config/
|-- env.py
|-- settings/
|   |-- __init__.py
|   |-- base.py
|   |-- apps.py
|   |-- database.py
|   |-- middleware.py
|   |-- security.py
|   `-- docs.py
`-- urls.py
```

Esse passo evita um `settings.py` verticalmente inflado sem abandonar o modo idiomático de configuração do Django.

## `core/`: Componentes Compartilhados e Fundacionais

O diretório `src/core/` representa a fundação compartilhada da aplicação. No estado atual, ele ainda é enxuto e concentra apenas tipos reutilizáveis.

### Componentes presentes hoje

- `types/route_entry.py`: contrato tipado para registro de routers.
- `types/http_error_schema.py`: schema básico para respostas de erro.

### Leitura arquitetural

Mesmo sendo pequeno, `core/` já cumpre um papel importante: concentrar artefatos transversais que não pertencem a um domínio específico.

Isso está alinhado com a proposta de manter fora dos módulos:

- tipos compartilhados;
- contratos HTTP comuns;
- utilitários transversais;
- convenções globais da aplicação.

### Aderência e divergência em relação à proposta

**Aderência**

- Já existe uma base para tipagem compartilhada.
- O projeto reconhece a necessidade de contratos comuns para roteamento e erro.

**Divergência**

- Ainda não há middlewares próprios para filtragem ou enriquecimento de erros.
- Ainda não existe padronização global de envelope HTTP para sucesso e falha.
- Não há `constants/`, `helpers/`, `exceptions/` ou utilitários transversais.
- O schema de erro ainda é mínimo e está explicitamente marcado para evolução.
- A lista de `MIDDLEWARE` em `settings.py` contém apenas middlewares padrão do Django, o que confirma que preocupações transversais próprias da API ainda não foram extraídas para `core/`.

Estado atual do schema:

```python
class ErrorShema(Schema):
    message: str
```

### Papel esperado de `core/` na arquitetura alvo

Em uma evolução natural, `core/` deve concentrar:

- middlewares;
- exceções de domínio e de aplicação;
- formatadores de resposta;
- constantes globais;
- helpers puros;
- tipos reutilizáveis;
- abstrações comuns para paginação, filtros e auditoria.

Exemplo de expansão possível:

```text
src/core/
|-- constants/
|-- exceptions/
|-- helpers/
|-- middleware/
|-- responses/
|-- types/
`-- validators/
```

## `modules/`: Organização do Domínio da Aplicação

O diretório `src/modules/` é o principal elemento de identidade arquitetural do projeto. Ele organiza a aplicação por contexto funcional, e não por tecnologia.

Atualmente existem dois módulos:

- `cidades`
- `territorios`

Cada módulo contém:

- `apps.py`
- `models.py`
- `schemas.py`
- `routes.py`
- `tests.py`
- `migrations/`

### Benefícios da estrutura atual

- alto grau de coesão por feature;
- navegação simples;
- baixo atrito para localizar regras e contratos;
- facilidade para evoluir um módulo sem percorrer toda a aplicação.

Essa organização já é uma boa base para times pequenos e médios, porque cada módulo se comporta como uma unidade de negócio relativamente independente.

### Papel de cada artefato por módulo

#### `models.py`

Define a persistência com o ORM do Django.

Exemplos atuais:

- `Territorios` com `id` e `name`;
- `Cidades` com `codigo_ibge`, `nome` e relacionamento com `Territorios`.

#### `schemas.py`

Define contratos de entrada e saída usando Django Ninja/Pydantic.

Esse ponto é muito positivo porque separa claramente:

- formato HTTP de entrada;
- formato HTTP de saída;
- modelo de persistência.

Isso evita expor diretamente o modelo do Django como contrato externo.

#### `routes.py`

Implementa os endpoints HTTP do módulo com `Router`.

No estado atual, `routes.py` acumula:

- definição de rotas;
- validação simples;
- consultas ao ORM;
- criação e atualização de entidades;
- tratamento de ausência de registros.

Esse desenho funciona, mas também revela o principal desvio em relação ao objetivo NestJS-like.

### Service Layer: proposta versus implementação atual

#### O que a proposta espera

A proposta arquitetural menciona explicitamente uma **Service Layer** para desacoplar regras de negócio das rotas/views. Em um desenho mais próximo do NestJS, `routes.py` deveria atuar como camada fina de transporte, delegando comportamento para serviços.

Exemplo ideal:

```text
routes.py -> services.py -> repositories.py/models.py
```

#### O que o código atual faz

Hoje, a lógica está diretamente nas rotas. Exemplo de responsabilidades atualmente em `routes.py`:

- buscar entidades no banco;
- aplicar filtros;
- decidir paginação por `limit` e `offset`;
- criar registros;
- atualizar campos;
- lançar `HttpError` quando o recurso não existe.

Isso significa que a aplicação **ainda não implementa formalmente a Service Layer**. A estrutura modular prepara bem esse passo, mas ele ainda não foi materializado.

#### Impacto arquitetural dessa escolha

**Vantagens no estágio atual**

- menor quantidade de arquivos;
- CRUD simples com leitura direta;
- pouca cerimônia para um projeto pequeno.

**Limitações conforme o sistema cresce**

- regras de negócio ficam acopladas ao transporte HTTP;
- testes unitários ficam mais difíceis, pois a lógica depende mais da camada web/ORM;
- reutilização de regras entre endpoints tende a gerar duplicação;
- mudanças mais sofisticadas de validação, autorização, cache ou observabilidade exigirão mais refatoração.

### Evolução recomendada para cada módulo

Uma evolução alinhada à proposta seria:

```text
src/modules/
`-- cidades/
    |-- apps.py
    |-- models.py
    |-- schemas.py
    |-- routes.py
    |-- services.py
    |-- repositories.py
    |-- selectors.py
    |-- exceptions.py
    `-- tests/
```

Com essa divisão:

- `routes.py` recebe e responde HTTP;
- `services.py` centraliza regras de negócio;
- `repositories.py` encapsula acesso a dados quando fizer sentido;
- `selectors.py` concentra queries de leitura mais complexas;
- `exceptions.py` define erros sem dependência direta da camada HTTP.

## `infra/`: Opcional Hoje, Estratégico Amanhã

No estado atual, **não existe uma pasta `infra/`**. Isso não é um problema para o tamanho atual do projeto, mas vale registrar o papel que ela pode assumir na evolução arquitetural.

### O que hoje cumpre parcialmente esse papel

- `docker-compose.yml` define a dependência externa de PostgreSQL.
- `DATABASE_URL` em `env.py` e `settings.py` centraliza a conexão com o banco.
- O ORM do Django funciona como principal mecanismo de persistência.

### Limitações do estado atual

As integrações externas ainda estão implícitas ou espalhadas entre configuração e domínio. Não há uma camada clara para:

- conexões externas;
- cache;
- filas;
- clientes HTTP;
- provedores de storage;
- observabilidade;
- integrações com serviços terceiros.

### Papel recomendado para `infra/`

Se o projeto passar a consumir mais serviços externos, `infra/` pode assumir responsabilidades como:

```text
src/infra/
|-- db/
|-- cache/
|-- http/
|-- messaging/
|-- storage/
`-- observability/
```

Essa separação ajuda a impedir que detalhes de implementação vazem para `modules/` e `core/`.

## Padrões de Teste

O projeto já usa `pytest` com `pytest.ini` configurado para Django e atualmente adota testes localizados por módulo em arquivos `tests.py`.

### Abordagem atual identificada no código

Hoje os testes estão em:

- `src/modules/cidades/tests.py`
- `src/modules/territorios/tests.py`

Essa abordagem é válida e coerente com a organização vertical da aplicação. Ela aproxima o teste da feature correspondente e reduz o custo de navegação.

Também é importante notar que os testes atuais exercitam a aplicação via `django.test.Client`, chamando endpoints HTTP reais. Na prática, isso significa que o projeto hoje privilegia **testes de API/integrados ao framework**, e não testes unitários isolados de regras de negócio. Esse retrato é compatível com a ausência de uma Service Layer explícita.

### Abordagem 1: repositório `tests/` centralizado na raiz

Estrutura sugerida:

```text
tests/
|-- modules/
|   |-- cidades/
|   `-- territorios/
|-- integration/
`-- e2e/
```

**Vantagens**

- visão global da estratégia de testes;
- separação explícita entre unitário, integração e ponta a ponta;
- útil em times grandes ou pipelines mais sofisticados.

**Desvantagens**

- afasta os testes do contexto funcional;
- aumenta custo de navegação para mudanças simples;
- pode perder a correspondência direta com cada módulo.

### Abordagem 2: pastas `tests/` dentro de cada módulo

Estrutura sugerida:

```text
src/modules/
`-- cidades/
    |-- routes.py
    |-- services.py
    `-- tests/
        |-- test_routes.py
        |-- test_services.py
        `-- factories.py
```

**Vantagens**

- reforça coesão por feature;
- facilita manutenção por contexto de domínio;
- combina bem com a filosofia modular inspirada em NestJS.

**Desvantagens**

- testes transversais podem ficar dispersos;
- requer disciplina para padrões consistentes entre módulos.

### Recomendação para este projeto

Para a arquitetura proposta, a melhor evolução tende a ser **manter os testes próximos dos módulos**, mas trocar o arquivo único `tests.py` por uma pasta `tests/` em cada módulo.

Isso preserva a modularidade e abre espaço para separar:

- testes de rota;
- testes de serviço;
- testes de integração com persistência;
- fixtures e factories locais.

## Aderência Atual à Proposta Arquitetural

### O que o projeto já faz bem

- Organiza a aplicação por domínio em `modules/`.
- Usa contratos explícitos de entrada e saída com schemas.
- Centraliza bootstrap e configuração em `config/`.
- Valida variáveis de ambiente antecipadamente.
- Centraliza o registro das rotas da API.
- Mantém cada feature como uma unidade relativamente coesa.
- Já possui testes automatizados por módulo.

### Onde o projeto diverge da proposta ideal

- Ainda não há Service Layer formal.
- A lógica de negócio está diretamente em `routes.py`.
- `core/` ainda não concentra middlewares, helpers, constantes e respostas padronizadas.
- `settings.py` ainda não foi modularizado.
- Não existe `infra/` para integrações externas.
- Não há distinção clara entre erros de domínio, erros de aplicação e erros HTTP.
- Não há envelope uniforme de resposta para sucesso e falha.

## Evolução da Arquitetura

### Como a estrutura atual permite crescimento

Mesmo sem todas as camadas previstas, a estrutura já é um bom ponto de partida para evolução porque:

- novos módulos podem ser adicionados com baixo impacto lateral;
- a composição por routers permite ampliar a API sem inflar o núcleo da aplicação;
- a separação entre `models` e `schemas` já reduz acoplamento entre persistência e contrato externo;
- a organização por feature facilita refatoração incremental.

Em outras palavras, o projeto não está “preso” a um monólito desorganizado. Ele é um **monólito modular**, o que é um excelente estágio intermediário para crescer com segurança.

### Próximos passos evolutivos recomendados

#### 1. Introduzir Service Layer

Primeiro passo mais importante:

- mover regras de negócio de `routes.py` para `services.py`;
- manter rotas finas e focadas em HTTP;
- tornar testes unitários mais simples e rápidos.

#### 2. Extrair componentes compartilhados para `core/`

- respostas padronizadas;
- exceções customizadas;
- paginação e filtros reutilizáveis;
- helpers puros;
- middlewares transversais.

#### 3. Modularizar `settings`

- separar apps, banco, segurança, middleware e documentação;
- facilitar manutenção conforme a base crescer.

#### 4. Introduzir `infra/` quando surgirem integrações

- cache;
- filas;
- clientes externos;
- storage;
- observabilidade.

## Caminho para Clean Architecture ou Hexagonal

A estrutura atual facilita a adoção gradual de padrões mais sofisticados, sem exigir reescrita completa.

### Migração para Clean Architecture

Os módulos atuais já podem ser reorganizados para isolar:

- entidades e regras de negócio;
- casos de uso;
- adaptadores de entrada;
- adaptadores de saída.

Exemplo de direção:

```text
src/modules/cidades/
|-- domain/
|-- application/
|-- infra/
|-- presentation/
`-- tests/
```

### Migração para Hexagonal

Os serviços podem passar a depender de portas abstratas, deixando ORM, cache e clientes externos como adaptadores.

Exemplo conceitual:

```text
HTTP Router -> Application Service -> Port -> Adapter -> Django ORM / External Service
```

Essa transição fica muito mais viável porque o projeto já:

- separa funcionalidades por módulo;
- usa contratos explícitos;
- centraliza composição de rotas.

O principal passo necessário antes disso é remover lógica de negócio da camada HTTP.

## Caminho para Microserviços

A modularidade atual também favorece uma futura extração de bounded contexts para serviços independentes.

Os módulos `cidades` e `territorios` já se comportam como candidatos naturais a fronteiras de serviço porque possuem:

- modelos próprios;
- schemas próprios;
- rotas próprias;
- testes próprios.

Antes de migrar para microserviços, seria recomendável:

- formalizar services por módulo;
- reduzir dependências diretas entre módulos;
- isolar integrações externas em `infra/`;
- explicitar contratos internos e eventos de domínio quando necessário.

Enquanto isso, manter um **monólito modular bem organizado** é a decisão mais pragmática e sustentável.

## Conclusão

O projeto já materializa uma base arquitetural saudável, principalmente pela **organização modular por domínio**, pela **validação antecipada de ambiente** e pela **composição central de rotas** com Django Ninja. Essa fundação é consistente com a intenção de aproximar Django da experiência de modularidade e DX popularizada pelo NestJS.

Ao mesmo tempo, a análise do código mostra que a arquitetura ainda está em uma fase intermediária: a inspiração já aparece na estrutura, mas ainda não foi totalmente traduzida em camadas como **Service Layer**, **core transversal mais robusto**, **`infra/` explícita** e **configuração modularizada**.

Em resumo, a arquitetura atual é bem escolhida para o estágio do projeto:

- simples o suficiente para manter velocidade;
- organizada o suficiente para evitar caos;
- modular o suficiente para suportar evolução.

O próximo salto de maturidade não exige ruptura, apenas **refinamento incremental** sobre a base já existente.
