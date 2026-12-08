# ЗС 10. CI/CD-құбыржол және DORA дашборды

## 1. Құбыржол

Файл: [`.github/workflows/ci.yml`](../.github/workflows/ci.yml). Ашық репозиторийде минуттар шектеусіз.

```mermaid
flowchart LR
  push[push / PR] --> lint[lint<br/>ruff check + format]
  lint --> test[test<br/>pytest 28 тест]
  test --> e2e[e2e<br/>Playwright]
  push --> sec[security<br/>Trivy + gitleaks]
  test --> build[build<br/>Docker образы + /health]
  sec --> build
  build --> art[(artifact<br/>docker-image.tar.gz)]
  build --> deploy[deploy<br/>тек main]
```

| Кезең | Не тексереді | Сәтсіздік шарты |
|---|---|---|
| lint | Код стилі, импорттар, қателер | Кез келген ruff ескертуі |
| test | Unit/integration тесттер, JUnit есебі | Кез келген сәтсіз тест |
| e2e | Браузерде тіркелу → брондау → төлем → QR | Сәтсіз сценарий |
| security | Тәуелділіктердегі осалдықтар, коммиттердегі құпиялар | CRITICAL осалдық немесе құпия |
| build | Docker образы жиналып, `/health` жауап береді | Құрастыру немесе healthcheck қатесі |
| deploy | Демо-стендке релиз | Тек `main` бұтағы, `demo` environment |

Қосымша workflow-лар: `dora.yml` (әр CI-дан кейін метрикаларды жинайды), `status-report.yml` (апта сайынғы есеп), `dependabot.yml`.

## 2. Негізгі бұтақты қорғау

GitHub → Settings → Branches → `main`:
- Require a pull request before merging (1 approval);
- Require status checks: `lint`, `test`, `e2e`, `security`, `build`;
- Require branches to be up to date;
- Block force pushes.

## 3. DORA дашборды

Скрипт: [`scripts/dora.py`](../scripts/dora.py). Деректерді GitHub REST API-ден алады (`actions/workflows/ci.yml/runs`, тек `main`).

```bash
python scripts/dora.py --repo <owner>/TicketHub --days 30
```

Нәтижесінде `reports/dora.json` және `reports/dora.png` файлдары шығады. Оларды Streamlit дашборды (ЗС 14) пен Actions артефактысы (`dora-report`) көрсетеді.

| Метрика | Қалай есептеледі |
|---|---|
| Deployment frequency | main-дегі сәтті CI-іске қосулар саны / апта |
| Lead time for changes | коммит уақытынан сәтті pipeline аяқталғанға дейін (медиана) |
| Change failure rate | сәтсіз іске қосулар / барлық іске қосулар |
| Time to restore | сәтсіз іске қосудан келесі сәтті іске қосуға дейін (медиана) |

### Ағымдағы деңгей

_`reports/dora.json` нәтижесінен толтырылады:_

| Метрика | Мәні | Деңгей (DORA) |
|---|---|---|
| Deployment frequency | | |
| Lead time | | |
| Change failure rate | | |
| Time to restore | | |

### Екі жақсарту

1. **Тесттерді параллельдеу және pip кэші.** Күтілетін әсер: lead time 30 %-ға қысқарады. Метрика: pipeline ұзақтығының медианасы.
2. **Pre-commit (ruff) жергілікті түрде.** Күтілетін әсер: lint-тен құлайтын іске қосулар азайып, change failure rate кемінде 2 есе төмендейді.

## 4. Релиз жоспары

| Өріс | Мәні |
|---|---|
| Релиз терезесі | Сейсенбі мен бейсенбі, 11:00–13:00. Іс-шара күні және сатылым ашылатын күні релиз жасалмайды |
| Жауаптылар | Release manager — PM; орындаушы — Backend; тексеруші — QA |
| Хабарлау | Релизден 1 күн бұрын зал әкімшілеріне; релизден кейін changelog жіберіледі |

### Релиз чек-парағы
- [ ] CI жасыл, барлық тексерулер өтті
- [ ] UAT ескертулерінің критикалықтары жабылды
- [ ] ДҚ-ның сақтық көшірмесі жасалды (`cp tickethub.db backups/$(date +%F).db`)
- [ ] `.env` айнымалылары тексерілді (`SECRET_KEY`, `ADMIN_PASSWORD`)
- [ ] Docker образы нұсқамен белгіленді (`tickethub:1.2.0`)
- [ ] Релизден кейін: `/health` = ok, басты бет ашылады, тест брондау → қайтару өтеді
- [ ] Uptime Kuma 15 минут ішінде жасыл

### Кері қайтару жоспары
1. Триггер: `/health` жауап бермейді, немесе 15 минут ішінде 5xx > 2 %, немесе checkout істемейді.
2. `docker compose down`, содан кейін алдыңғы образ тегін қою: `docker compose up -d` (`image: tickethub:<алдыңғы>`).
3. ДҚ схемасы өзгерген болса — релиз алдындағы сақтық көшірмені қалпына келтіру.
4. Зал әкімшілеріне хабарлау, инцидент ашу (ЗС 11 runbook).
