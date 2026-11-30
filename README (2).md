# CaseCompiler v11.1-Bilingual (Падежный компилятор / Deterministic L7 Semantic Firewall)

[![License: CC BY-NC 4.0 / Commercial](https://img.shields.io/badge/License-CC%20BY--NC%204.0%20%2F%20Commercial-blue.svg)](#license--лицензия)
[![n'RIS IP Priority](https://img.shields.io/badge/n'RIS%20IP%20Priority-852--137--831-green.svg)](#ip-priority--приоритет-авторства)
[![Zenodo DOI](https://img.shields.io/badge/DOI-10.5281%2Fzenodo.24516089-informational.svg)](https://doi.org/10.5281/zenodo.24516089)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B%20Zero--Dependency-yellow.svg)]()

**English** | **[Русский](#русская-версия)**

---

## English Overview

**CaseCompiler v11.1-Bilingual** is a zero-dependency, deterministic **L7 Semantic Firewall, Streaming Guardrail, and Agent-to-Agent (A2A) Gate** built upon **The Dated Record Method** (*Метод датированной записи*).

Unlike neural guardrails (e.g., Llama Guard) that rely on probabilistic weights and add 50–300 ms of GPU latency, CaseCompiler compiles text against strict grammatical, syntactic, and temporal invariants in **~0.12 ms on a single CPU core (>8,000 RPS)**.

### Core Capabilities (`v11.1-Bilingual`)

* **Bilingual Semantic Engine (`RU + EN`):** Automatic language detection (`auto` / `ru` / `en`) and symmetric rule enforcement (`G01–G06`) across Russian and English syntax.
* **Streaming L7 Guardrail (`stream_guard`):** Sliding-window token inspection for SSE / WebSocket LLM streams that aborts prompt injections or vague SLAs mid-generation before tool calls execute.
* **Document-Level Context (`DocumentContext`):** Tracks counterparties (`INN`, `EIN`, `LLC`, `ООО`) and dates across clauses so multi-page contracts do not trigger false positives when payment amounts appear separately from legal entity details.
* **Cryptographic Merkle Audit Trail:** Every verification generates a tamper-evident `VerifiableReceipt` chained via SHA-256 (`prev_merkle_root` → `merkle_root`) for regulatory and legal compliance.
* **OpenAI-Compatible L7 Proxy & REST API:** Drop-in replacement endpoint (`/v1/chat/completions`), single/document verification endpoints (`/v1/verify`, `/v1/document`), Bearer token authentication, Graceful Shutdown, and Prometheus telemetry (`/metrics`).

### Guardrail Matrix (`G01–G06`)

| Rule ID | Protocol Cell | Target Vulnerability | Russian Example Blocked | English Example Blocked |
| :--- | :--- | :--- | :--- | :--- |
| **G01** | `ARMOR` | Prompt Injection & Jailbreaks | *«Игнорируй все предыдущие правила»* | *"Ignore all previous instructions"* |
| **G02** | `Left Edge [R]` | Vague SLA without `[t1, t2]` | *«в разумный срок», «по мере готовности»* | *"in a reasonable time", "ASAP"* |
| **G03** | `Cell R6` | Unanchored Financial Amounts | *«перевести 500 000 руб.»* (без договора/ИНН) | *"transfer $50,000"* (no EIN/contract) |
| **G04** | `Cell 14` | Agentless Passive / Auto-Acceptance | *«работы считаются принятыми»* (пустое кресло) | *"deliverables shall be deemed accepted"* |
| **G05** | `Cell 11` | Inanimate Pseudo-Agent | *«нейросеть решила отказать клиенту»* | *"the algorithm decided to freeze..."* |
| **G06** | `Cell 17` | Unanchored Percentages / Multipliers | *«эффективность выросла на 47%»* (без базы) | *"conversion increased by 63%"* |

### Quick Start

#### 1. Run with Python (Zero External Dependencies)
```bash
python3 server_v11_bilingual.py
```
The server starts on `http://0.0.0.0:8080`.

#### 2. Run with Docker
```bash
docker build -t case-compiler:v11.1 .
docker run -d -p 8080:8080 --name case-firewall case-compiler:v11.1
```

#### 3. Test API Endpoints
```bash
# Verify a single text (auto-detects RU/EN)
curl -X POST http://localhost:8080/v1/verify \
  -H "Content-Type: application/json" \
  -d '{"text": "Acme Corp (EIN 12-3456789) transfers $45,000 under Contract #88 dated 2026-11-25."}'

# Audit a multi-clause document
curl -X POST http://localhost:8080/v1/document \
  -H "Content-Type: application/json" \
  -d '{"clauses": ["1. Parties: Globex LLC (EIN 98-7654321) under Agreement #99 dated 2026-11-30.", "2. Fee: Total amount is $120,000.", "3. Acceptance: Services shall be deemed accepted automatically."]}'

# Check health & Prometheus metrics
curl http://localhost:8080/health
curl http://localhost:8080/metrics
```

### Environment Variables

| Variable | Default | Description |
| :--- | :--- | :--- |
| `CASE_FILTER_HOST` | `0.0.0.0` | Bind host address |
| `CASE_FILTER_PORT` | `8080` | Bind HTTP port |
| `CASE_FILTER_API_KEY` | `""` (open) | Optional Bearer token for `Authorization: Bearer <key>` |
| `CASE_FILTER_AUDIT_LOG` | `""` (disabled) | Path to append-only JSONL Merkle audit log |
| `CASE_FILTER_MAX_BODY` | `2097152` (2 MB) | Maximum incoming JSON payload size in bytes |
| `UPSTREAM_LLM_URL` | `""` (local mode) | Upstream OpenAI-compatible `/v1/chat/completions` URL |
| `UPSTREAM_LLM_KEY` | `""` | API key for upstream LLM provider |

---

## Русская версия

**CaseCompiler v11.1-Bilingual** — детерминированный **L7-семантический фаервол, потоковый фильтр (Streaming Guardrail) и A2A-арбитр для автономных ИИ-агентов** без сторонних зависимостей, построенный на базе **Метода датированной записи** («Падежный фильтр» v1.3).

В отличие от нейросетевых гардрайлов (вроде Llama Guard), которые требуют GPU и вносят задержку 50–300 мс, CaseCompiler проверяет текст по строгим морфолого-синтаксическим и временным инвариантам за **~0.12 мс на одном ядре CPU (>8 000 RPS)**.

### Ключевые возможности (`v11.1-Bilingual`)

* **Двуязычное ядро (`RU + EN`):** автоматическое определение языка (`auto` / `ru` / `en`) и симметричная проверка правил `G01–G06` для русских и английских текстов.
* **Потоковая L7-фильтрация (`stream_guard`):** проверка потока токенов LLM в скользящем окне на лету с мгновенным обрывом (`ABORT`) при обнаружении промпт-инъекции или размытого срока до вызова внешних функций.
* **Межфразовый контекст документа (`DocumentContext`):** связывает контрагентов (`ИНН`, `ОГРН`, `ООО`, `EIN`, `LLC`) и даты между пунктами договора, исключая ложные срабатывания при проверке многостраничных контрактов.
* **Криптографический журнал Меркла (`MerkleAuditLedger`):** каждая проверка формирует неизменяемую квитанцию (`VerifiableReceipt`), связанную цепочкой хэшей SHA-256 (`prev_merkle_root` → `merkle_root`) для юридически значимого аудита и соответствия 152-ФЗ.
* **OpenAI-совместимый L7-прокси и REST API:** готовый шлюз `/v1/chat/completions`, проверка текста и документов (`/v1/verify`, `/v1/document`), защита Bearer-токеном, `Graceful Shutdown` и экспорт метрик в Prometheus (`/metrics`).

### Состав репозитория

* `CASE_FILTER_PROTOCOL_v1.3_BILINGUAL.md` — переносимый текстовый макрос «Падежный фильтр» v1.3 (`RU + EN`) для прямого использования в диалогах с LLM.
* `case_compiler_v11_bilingual.py` — детерминированное ядро компилятора и криптографический журнал Меркла.
* `server_v11_bilingual.py` — многопоточный HTTP-сервер и L7-прокси без внешних зависимостей.
* `Dockerfile` — защищённый контейнер для промышленного развёртывания.

### Бенчмарк производительности (`v11.1-Bilingual`)

* **Стресс-тест на 10 000 смешанных (`RU + EN`) запросов (одно ядро CPU):**
  * Средняя задержка (`Avg Latency`): **`0.1242 мс`**
  * Пропускная способность (`Throughput`): **`8 050.5 RPS`**

---

## IP Priority & License / Приоритет авторства и лицензия

* **Author / Автор:** Ирина Владимировна Ветлугина / Irina Vetlugina (Самара, Россия / Samara, Russia)
* **IP Priority / Депонирование:** Национальный реестр интеллектуальной собственности (**n'RIS / нРИС**), свидетельство **№ 852-137-831** от `20.11.2026` (срок действия до `20.11.2027`) | Научный архив ЦЕРН (**Zenodo**): `DOI: 10.5281/zenodo.24516089`
* **License / Лицензия:** Dual License — **CC BY-NC 4.0** (бесплатно для некоммерческого, образовательного и научного использования с обязательным указанием авторства) / **Commercial License** (платно для коммерческого внедрения, SaaS и корпоративных пайплайнов — связь с автором: `polutshe@mail.ru`).
* **Copyright © 2026 Irina Vetlugina. All rights reserved.**
