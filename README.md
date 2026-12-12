# TicketHub

Концерттерге, театр қойылымдарына, кино мен спорт іс-шараларына онлайн билет брондау жүйесі.

Пайдаланушы зал схемасынан орын таңдайды, оны 10 минут ұстап тұрып төлейді және QR-кодты билет алады. Зал әкімшісі іс-шараларды басқарады, сату статистикасын көреді және кіре берісте билеттерді тексереді. Сайт қазақ, орыс және ағылшын тілдерінде жұмыс істейді. Жиі қойылатын сұрақтарға AI-көмекші жауап береді.

> «IT-жобаларды басқару» пәні бойынша тұтас жоба. 15 зертханалық жұмыстың артефакттары [`docs/`](docs) папкасында.

## Мүмкіндіктер

- Іс-шаралар каталогы: қала мен санат бойынша сүзгі, іздеу
- Залдың интерактивті схемасы, VIP қатарлар, бір брондауда 6 орынға дейін
- Орындарды уақытша ұстау (hold) және бір орынды екі рет сатудан қорғау
- Демо-төлем, QR-билет, «Менің билеттерім», 24 сағат бұрын қайтару
- Әкімші панелі: іс-шара қосу/өзгерту, сату мен толымдылық, QR бойынша check-in
- AI-көмекші: Gemini API, сервис ережелері мен іс-шаралар тізіміне сүйеніп жауап береді (`.env` → `GEMINI_API_KEY`)
- REST API: `/api/events`, `/api/events/{id}/seats`, `/api/assistant`, `/health`

## Іске қосу

### Docker

```bash
docker compose up --build
```

Сайт: http://localhost:8000. Мониторингпен (Uptime Kuma, http://localhost:3001) іске қосу:

```bash
docker compose --profile monitoring up --build
```

### Python арқылы

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS / Linux
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Әкімші аккаунты: `admin@tickethub.kz` / `admin12345`. Продта оны `.env` арқылы міндетті түрде өзгерту керек (`.env.example` файлын қараңыз).

## Тесттер

```bash
pip install -r requirements-dev.txt
pytest -q
python -m playwright install chromium
pytest tests/e2e -o addopts="" --base-url http://localhost:8000
k6 run loadtest/k6.js
```

## Жоба құрылымы

```
app/                  FastAPI қолданбасы (routers, templates, static)
tests/                pytest + Playwright
loadtest/             k6 сценарийі
evals/                AI-көмекшінің eval-жиынтығы мен нәтижелері
notebooks/            Монте-Карло болжамы
scripts/              DORA, ағын метрикалары, статус-есеп, деректер экспорты
dashboard/            Streamlit жоба дашборды
data/                 Жоспарлау деректері (тәуекелдер, бюджет, WSJF, ...)
docs/                 Зертханалық жұмыстар, ADR, қаржы моделі
.github/workflows/    CI/CD, DORA, апта сайынғы статус-есеп
```

## Зертханалық жұмыстар

| ЗС | Тақырып | Құжат |
|---|---|---|
| 1 | Еңбек нарығы және сәтсіз жобаны талдау | [lab01](docs/lab01-market-and-case.md) |
| 2 | Жеткізу моделі, ADR | [lab02](docs/lab02-delivery-model.md), [adr/](docs/adr) |
| 3 | Бизнес-кейс, жарғы, қаржы моделі | [lab03](docs/lab03-business-case.md), [xlsx](docs/finance/tickethub_finance.xlsx) |
| 4 | Story map, бэклог, NFR | [lab04](docs/lab04-requirements.md) |
| 5 | WBS, релиздер, тәуелділіктер, RACI | [lab05](docs/lab05-plan.md) |
| 6 | Монте-Карло | [lab06](docs/lab06-forecast.md), [notebook](notebooks/monte_carlo.ipynb) |
| 7 | Тәуекелдер, STRIDE, сәйкестік | [lab07](docs/lab07-risks-security.md) |
| 8 | SoW, SLA/SLO, бюджет | [lab08](docs/lab08-sow-sla-budget.md) |
| 9 | Екі спринт, ағын метрикалары | [lab09](docs/lab09-sprints.md) |
| 10 | CI/CD, DORA | [lab10](docs/lab10-cicd-dora.md) |
| 11 | Тестілеу, UAT, postmortem, runbook | [lab11](docs/lab11-quality.md) |
| 12 | AI-функция: eval, құн, тәуекелдер | [lab12](docs/lab12-ai-feature.md) |
| 13 | PM-ассистент | [lab13](docs/lab13-pm-assistant.md) |
| 14 | WSJF, дашборд, статус-есеп | [lab14](docs/lab14-portfolio-status.md) |
| 15 | Қорғау, сабақтар | [lab15](docs/lab15-defense.md) |

## Стек

Python 3.12 · FastAPI · SQLAlchemy 2 · Jinja2 · SQLite / PostgreSQL · Docker · GitHub Actions · pytest · Playwright · k6 · Trivy · gitleaks · Streamlit
