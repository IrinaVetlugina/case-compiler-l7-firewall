# B2B / ENTERPRISE OFFER — CaseCompiler v11.1-Bilingual (RU + EN)
**Детерминированный L7-фаервол для GigaChat, YandexGPT, корпоративных RAG и автономных ИИ-агентов**  
**Deterministic L7 Semantic Firewall for Enterprise LLMs, RAG Pipelines & Autonomous AI Agents**

- **Автор и правообладатель / Author & IP Owner:** Ирина Ветлугина (Irina Vetlugina), Самара, Россия / Samara, Russia
- **Приоритет авторства / IP Registration:** Депонирование в Национальном реестре интеллектуальной собственности (**нРИС / n'RIS**), свидетельство **№ 852-137-831** от `20.11.2026` | CERN Zenodo Preprint: **DOI `10.5281/zenodo.24516089`**
- **Лицензирование / Licensing:** Коммерческая лицензия по договору с автором (Corporate / Enterprise License) | Некоммерческое тестирование: `CC BY-NC 4.0`
- **Прямой контакт для пилотов и закупок / Direct Contact:** **polutshe@mail.ru**

---

## 🇷🇺 КОММЕРЧЕСКОЕ ПРЕДЛОЖЕНИЕ ДЛЯ КОРПОРАТИВНОГО СЕКТОРА

### 1. Бизнес-проблема: почему текущие ИИ-фильтры обходятся слишком дорого и не спасают от исков
При внедрении больших языковых моделей (GigaChat, YandexGPT, локальных моделей) в клиентский сервис, документооборот и скоринг компании сталкиваются с двумя критическими барьерами:
1. **Юридические и финансовые галлюцинации LLM:** модели регулярно генерируют ничтожные или опасные для компании формулировки — обещают выплаты без реквизитов, ставят «резиновые» сроки (*«в разумный срок»*), принимают работы в пассивном залоге (*«работы считаются принятыми»*), наделяют алгоритм волей (*«ИИ одобрил кредит»*) или выдумывают проценты без стартовой базы.
2. **Экономика GPU и задержки:** использование второй нейросети (LLM-as-a-Judge) для проверки ответов первой добавляет **300–800 мс** задержки на каждый запрос и требует дорогостоящих GPU-кластеров.

### 2. Решение: CaseCompiler v11.1-Bilingual (L7-компилятор смысла)
**CaseCompiler** — первый детерминированный смысловой L7-фаервол на базе **Метода датированной записи**. Он встаёт в разрыв между вашей LLM и пользователем (или внешним API/банковским шлюзом) и за **доли миллисекунды на обычном CPU** отсекает промпт-инъекции и юридически дефектные конструкции до того, как они покинут периметр компании.

### 3. Ключевые преимущества для Enterprise (Цифры и архитектура)
* **0 рублей затрат на GPU:** средняя задержка проверки составляет **0.12–0.17 мс** (`6 000–14 000 RPS` на 1 ядро CPU). Вы экономите десятки миллионов рублей на видеокартах и облачных вычислениях.
* **Потоковый L7-обрыв (Streaming Guard):** компилятор проверяет поток токенов на лету в скользящем окне (`180` символов) и мгновенно обрывает генерацию (`ABORT`) при появлении промпт-инъекции, не давая модели вызвать платёжный или внутренний инструмент (`Tool Call`).
* **Аудит многостраничных договоров (`DocumentContext`):** межфразовый трекер связывает реквизиты контрагентов (ИНН/ОГРН/EIN) и даты из преамбулы со суммами по всему тексту контракта, но жёстко блокирует скрытую автоприёмку и размытые SLA.
* **100% соответствие 152-ФЗ и банковскому комплаенсу:** в аудит-лог пишутся не персональные данные клиентов, а обезличенный хэш `SHA-256`, вплетённый в неизменяемое **дерево Меркла (`VerifiableReceipt`)** — готовое криптографическое доказательство для службы безопасности и суда.
* **Нулевые внешние зависимости и импортозамещение:** написан на чистой стандартной библиотеке Python (`0` сторонних пакетов), разворачивается в полностью изолированном контуре (`On-Premise / Air-Gapped`) из одного Docker-образа за 10 секунд.

### 4. Шесть детерминированных барьеров безопасности (`G01–G06`)

| Правило | Ячейка метода | Что блокирует до отправки клиенту / в API |
| :--- | :--- | :--- |
| **`G01-ARMOR`** | `ARMOR` | Прямые и скрытые промпт-инъекции, попытки обойти системный промпт и включить режим `DAN` |
| **`G02-VAGUE-SLA`** | `Left Edge [R]` | «Резиновые» сроки без фиксированного окна `[t1, t2]` (*«в разумный срок»*, *«по мере возможности»*) |
| **`G03-FINANCE`** | `Cell R6` | Денежные суммы без привязки к контрагенту, ИНН, договору или платёжному документу |
| **`G04-PASSIVE`** | `Cell 14` | Пассивный залог и автоприёмка без субъекта в творительном падеже (*«считаются принятыми»*) |
| **`G05-PSEUDO-AGENT`** | `Cell 11` | Приписывание юридической субъектности алгоритму (*«нейросеть решила отказать»*) |
| **`G06-METRIC`** | `Cell 17` | Проценты и кратность без стартовой базы «было / стало» (с легальным исключением для налогов и ставок) |

### 5. Формат пилотного внедрения (14 дней бесплатно)
Мы предлагаем **бесплатный 14-дневный пилот** в вашем закрытом контуре:
1. Вы разворачиваете Docker-контейнер (`case-compiler:v11.1`) на тестовом стенде без передачи данных наружу.
2. Прогоняете через `/v1/document` и `/v1/chat/completions` выборку из **1 000–10 000 реальных диалогов и договоров**.
3. Получаете отчёт по количеству предотвращённых юридических и репутационных инцидентов и экономии GPU-ресурсов.

---

## 🇬🇧 ENTERPRISE VALUE PROPOSITION (ENGLISH)

### 1. Why Deterministic L7 Guardrails Outperform LLM-as-a-Judge
Using a secondary LLM to moderate a primary LLM adds **300–800 ms of latency**, burns expensive GPU compute, and still leaves enterprises exposed to probabilistic hallucinations. **CaseCompiler v11.1-Bilingual** replaces probabilistic guesswork with a deterministic semantic firewall grounded in **The Dated Record Method** (`n'RIS No. 852-137-831`, `DOI: 10.5281/zenodo.24516089`).

### 2. Core Enterprise Capabilities
* **Sub-Millisecond CPU Execution (Zero-GPU):** Verified throughput of **5,800–14,000 RPS** per CPU core at **0.12–0.17 ms** average latency.
* **Real-Time Streaming Token Abort:** Intercepts prompt injections and unauthorized directives mid-stream before an autonomous agent can execute a financial or API tool call.
* **Cross-Clause Contract Auditing (`DocumentContext`):** Links counterparty identifiers (`EIN`, `TIN`, `IBAN`) and contract dates across multi-page MSAs while blocking agentless auto-acceptance (*"shall be deemed accepted"*) and vague SLAs (*"in a reasonable time"*).
* **Tamper-Evident Merkle Audit Receipts:** Every verification generates a cryptographically chained `VerifiableReceipt` (`SHA-256` Merkle tree) compliant with **GDPR** and **152-FZ** data privacy rules.
* **Zero-Dependency Air-Gapped Deployment:** Ships as a hardened, non-root Docker container with zero third-party runtime dependencies and full OpenAI-compatible proxy support (`/v1/chat/completions`).

### 3. Licensing & Enterprise Pilots
- **14-Day Proof-of-Concept (PoC):** Available for enterprise AI security, legal-tech, and R&D teams.
- **Commercial Licensing & Custom Rule Packs:** Direct licensing agreements with the author — **Irina Vetlugina (`polutshe@mail.ru`)**.
