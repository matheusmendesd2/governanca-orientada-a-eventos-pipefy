# Governança Orientada a Eventos + Pipefy

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![GraphQL](https://img.shields.io/badge/GraphQL-E10098?style=for-the-badge&logo=graphql&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)
![Power BI](https://img.shields.io/badge/Power_BI-F2C811?style=for-the-badge&logo=powerbi&logoColor=black)
![Pipefy](https://img.shields.io/badge/Pipefy_API-303030?style=for-the-badge&logo=pipefy&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![Gemini](https://img.shields.io/badge/Gemini_IA-4285F4?style=for-the-badge&logo=google&logoColor=white)
![pytest](https://img.shields.io/badge/pytest-23%20tests-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white)

---

## Resumo Executivo

Este projeto é um **Motor Inteligente de Governança** — uma plataforma _event-driven_ projetada para a realidade de um Centro de Excelência (COE) / Centro de Serviços Compartilhados (CSC).

A solução substitui a auditoria manual de contratos e serviços por uma **governança 100% automatizada e orientada a eventos**. Ao receber dados diretamente do Pipefy via Webhooks em tempo real, o motor executa regras de negócio para:

- **Monitorar SLAs de fornecedores** com cálculo automático de estouro de prazo
- **Classificar despesas** entre OPEX e CAPEX sem intervenção humana
- **Calcular multas** (2% sobre o valor do serviço) quando o SLA é violado
- **Extrair dados estruturados** de logs técnicos não padronizados via Inteligência Artificial (Gemini)
- **Alimentar dashboards Power BI** com indicadores em tempo real para a diretoria

O resultado é a eliminação de planilhas manuais, redução do ciclo de auditoria de dias para segundos, e visibilidade financeira completa sobre a operação dos fornecedores.

---

## A Abordagem DMAIC na Engenharia do Projeto

### Define — Definir

**A dor de negócio:** Em um Centro de Excelência de telecomunicações, dezenas de fornecedores executam serviços críticos diariamente — desde manutenção de rede até instalação de novos ativos. Cada serviço é registrado como um card no Pipefy, mas a governança era feita de forma **manual e reativa**:

- Análise de SLA dependia de conferência humana de datas e prazos contratuais
- Classificação contábil (OPEX vs CAPEX) era subjetiva e inconsistente
- Multas contratuais deixavam de ser aplicadas por falta de rastreamento
- Relatórios gerenciais levavam dias para serem consolidados

### Measure — Medir

O sistema rastreia e disponibiliza os seguintes **KPIs em tempo real**:

| Indicador | Descrição | Fonte |
|---|---|---|
| **SLA Compliance Rate** | % de tickets dentro do prazo contratual | SLA Engine |
| **Penalties Total** | Valor total de multas aplicadas (R\$) | SLA Engine |
| **OPEX vs CAPEX** | Volume e proporção por categoria | Financial Classifier |
| **Average Resolution Time** | Tempo médio de resolução (horas) | SLA Engine |
| **Vendor Performance** | Ranking de compliance por fornecedor | Agregação SQL |
| **Monthly Trends** | Evolução mensal de breaches, penalidades e classificação | Série temporal |

### Analyze — Analisar

**O diagnóstico técnico:** A dependência de relatórios manuais gerava um delay de **5 a 10 dias úteis** nas decisões gerenciais. Os principais gargalos identificados:

1. **Erro humano** na classificação contábil — categorias eram interpretadas de forma diferente por cada analista
2. **Multas não aplicadas** — sem rastreamento automatizado, estouros de SLA passavam despercebidos
3. **Logs técnicos não padronizados** — o campo livre preenchido pelo técnico em campo continha informações valiosas, mas inacessíveis para auditoria
4. **Falta de visibilidade em tempo real** — a diretoria só tomava conhecimento de problemas semanas depois

### Improve — Melhorar

**A solução implementada — arquitetura moderna e automatizada:**

O sistema foi construído sob uma arquitetura **100% orientada a eventos**, eliminando qualquer necessidade de intervenção humana no ciclo de governança:

```
1. EVENTO (Pipefy → Webhook HTTP)
   Um card é criado ou atualizado no Pipefy. O sistema recebe
   o payload instantaneamente via POST /api/v1/webhook/pipefy.

2. PROCESSAMENTO (FastAPI + Regras de Negócio)
   • SLA Engine: compara created_at vs finished_at com o
     limite contratual do fornecedor. Se excedido, calcula
     multa de 2% sobre o valor do serviço.
   • Financial Classifier: avalia a categoria e classifica
     como OPEX (Manutenção/Suporte) ou CAPEX (Instalação de
     Ativo/Nova Rede). Categorias desconhecidas são delegadas
     ao LLM para decisão inteligente.
   • LLM Parser (Gemini): transforma o log técnico em texto
     livre em um JSON estruturado com causa raiz, componente
     afetado e indicador de negligência técnica.

3. PERSISTÊNCIA (PostgreSQL + SQLAlchemy 2.0)
   Os resultados são armazenados em um banco relacional com
   4 tabelas normalizadas (vendors, service_tickets,
   sla_metrics, financial_classifications) mais views
   desnormalizadas para consumo analítico.

4. AÇÃO (GraphQL → Pipefy)
   O sistema realiza uma mutação GraphQL no Pipefy, atualizando
   os campos do card original com os resultados do
   processamento — SLA, multa, classificação, causa raiz.
   O ciclo fecha-se sem que um ser humano precise tocar em
   uma planilha.

5. VISUALIZAÇÃO (Power BI + REST API)
   Os dados estão prontos para consumo no Power BI via
   DirectQuery (views vw_ticket_details e vw_monthly_summary)
   ou via endpoints REST protegidos por API Key.
```

### Control — Controlar

O ciclo de governança é continuamente monitorado através de:

- **Dashboard em Power BI** conectado diretamente ao PostgreSQL via DirectQuery, garantindo que a diretoria tenha **status reports em tempo real**
- **Endpoints REST** (`/api/v1/dashboard/summary`, `/vendor-performance`, `/monthly-trends`) com dados agregados e protegidos por API Key
- **23 testes automatizados** (unitários + integração + mocking) que validam as regras de negócio a cada deploy
- **Logs estruturados** com `structlog` e tratamento de exceções customizado, sem exposição de stack traces

---

## Hard Skills Dominadas

### Integração e APIs
- Consumo e mutação de dados em **GraphQL** nativo do Pipefy via `httpx` assíncrono
- Arquitetura **Event-Driven** com Webhooks em tempo real no FastAPI
- **Structured Outputs** com Gemini + Pydantic — transformação de texto livre em JSON validado

### Engenharia Back-end
- **Python 3.11+** com tipagem estrita (MyPy enforce, Ruff + Black)
- **FastAPI** com Dependency Injection, Pydantic schemas e validação automática
- **Clean Code** e **SOLID**: Repository Pattern, separação de camadas (API / Domain / Infrastructure)
- Testes com **pytest**, **pytest-asyncio**, **respx** (mocking) e SQLite em memória

### Bancos de Dados
- **PostgreSQL** com SQLAlchemy 2.0 (Mapped, mapped_column, AsyncSession)
- Modelagem relacional com 4 entidades, índices analíticos e chaves estrangeiras
- **Alembic** para migrações evolutivas
- Views desnormalizadas (`vw_ticket_details`, `vw_monthly_summary`) para performance em Power BI

### Business Intelligence
- Estruturação de dados para consumo direto no **Power BI** (DirectQuery)
- Endpoints REST agregados (SLA compliance, penalidades, tendências mensais)
- União de visão técnica (latência, erros) com visão de negócio (ROI, SLA, Saving)

---

## Arquitetura do Fluxo

```
  ┌──────────────────────────────────────────────────────────────────┐
  │                   EVENT-DRIVEN GOVERNANCE FLOW                   │
  └──────────────────────────────────────────────────────────────────┘

  ┌─────────────┐    1. Webhook     ┌──────────────────┐
  │             │ ─────────────────> │                  │
  │   Pipefy    │    POST /webhook   │   FastAPI App    │
  │  (Card ID)  │    (JSON payload)  │  (async handlers)│
  │             │ <───────────────── │                  │
  └─────────────┘    5. GraphQL      └────────┬─────────┘
       ▲               Mutation               │
       │          (update card fields)         │
       │                                       │
       │                              ┌────────▼────────┐
       │                              │   Domain Layer   │
       │                              │                  │
       │                              │  ┌────────────┐  │
       │                              │  │SLA Engine   │  │
       │                              │  │(multa 2%)   │  │
       │                              │  └────────────┘  │
       │                              │  ┌────────────┐  │
       │                              │  │Classifier   │  │
       │                              │  │OPEX vs CAPEX│  │
       │                              │  └────────────┘  │
       │                              │  ┌────────────┐  │
       │                              │  │LLM Parser  │  │
       │                              │  │(Gemini IA) │  │
       │                              │  └────────────┘  │
       │                              └────────┬─────────┘
       │                                       │
       │                              ┌────────▼────────┐
       │                              │  Infrastructure  │
       │                              │                  │
       │                              │  ┌────────────┐  │
       │                              │  │ PostgreSQL  │  │
       │                              │  │   + Views   │──│──> Power BI
       │                              │  └────────────┘  │       (DirectQuery)
       │                              │  ┌────────────┐  │
       └──────────────────────────────│──│ GraphQL    │  │
                                      │  │ (httpx)    │  │
                                      │  └────────────┘  │
                                      └──────────────────┘
```

---

## Instruções de Execução

### Pré-requisitos
- Python 3.11+
- Docker (para PostgreSQL) ou `uv` (gerenciador de pacotes)
- `GOV_PIPEFY_TOKEN` — token de autenticação da API do Pipefy
- `GOV_LLM_API_KEY` — chave da API do Google Gemini (opcional para testes)

### Setup rápido

```bash
# Clone o repositório
git clone https://github.com/matheusmendesd2/governanca-orientada-a-eventos-pipefy.git
cd event-driven-governance

# Instale as dependências com uv
uv sync --extra dev

# Configure as variáveis de ambiente
cp .env.example .env
# Edite .env com suas chaves:
#   GOV_DATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/governance
#   GOV_PIPEFY_TOKEN=seu_token
#   GOV_LLM_API_KEY=sua_chave_gemini
#   GOV_API_KEY=chave_para_dashboard

# Suba o PostgreSQL com Docker
docker compose up -d db

# Execute as migrações do banco
alembic upgrade head

# Inicie o servidor
uvicorn app.main:app --reload
```

### Executar os testes

```bash
pytest tests/ -v
# 23 testes — unitários, integração e mocking externo
```

### Endpoints disponíveis

| Método | Rota | Descrição | Autenticação |
|---|---|---|---|
| `POST` | `/api/v1/webhook/pipefy` | Recebe evento do Pipefy | — |
| `GET` | `/api/v1/dashboard/summary` | Métricas agregadas | `X-API-Key` |
| `GET` | `/api/v1/dashboard/vendor-performance` | Ranking de fornecedores | `X-API-Key` |
| `GET` | `/api/v1/dashboard/monthly-trends` | Tendências mensais | `X-API-Key` |
| `GET` | `/health` | Health check | — |
| `GET` | `/docs` | Swagger UI | — |

---

## Roadmap

```
Fase 1 ✅  Estrutura + Docker + Modelos SQLAlchemy + Alembic
Fase 2 ✅  API Webhook + Schemas Pydantic + Exception Handlers
Fase 3 ✅  SLA Engine + Financial Classifier + LLM Gemini
Fase 4 ✅  GraphQL Pipefy + Repository Pattern + Testes (23)
Extra  ✅  Dashboard REST + Views Power BI + API Key Auth
```

---

<p align="center">
  <i>Este projeto foi construído para demonstrar a convergência entre<br>
  Gestão de Processos (Lean/Governança) e Engenharia de Dados/Automação.<br>
  <b>Não é apenas um programa — é um motor de governança empresarial.</b></i>
</p>
