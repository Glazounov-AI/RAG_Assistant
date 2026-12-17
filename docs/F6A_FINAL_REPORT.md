# F6A — итоговый отчёт (03.12.2026)

Статус: техническая приёмка локальной среды GO; административное закрытие после проверки delivery SHA256, архивирования и очистки. VPS не обновлялся в рамках P3.3.

| Этап | Результат |
|---|---|
| P1 | Docker Compose, Python 3.14.4, UID 10001, отдельные volumes, общая сеть, persistence PASS |
| P2 | Cold backup, SHA256, восстановление в отдельные volumes, SQLite integrity 5/5 PASS |
| P2.1 | Независимый RAG, пакеты интеграции, D57/D58 закрыты локально, P01–P17 и E01–E14 PASS (E04 после повторной попытки) |
| P3.1 | Offline CI regression, smoke, JUnit PASS |
| P3.2 | Публикация проверенных образов GHCR и delivery PASS |
| P3.3 | Изолированное обновление, откат, повторное обновление PASS; D59 исправлен отдельно |

## Проверенные поставки

- RAG: commit `7a7d2605075a1d86eb0b70344c86fda79c7c3e32`, [CI 46874111320](https://github.com/Glazounov-AI/rag-assistant/actions/runs/46874111320), 117 тестов.
- `ghcr.io/glazounov-ai/rag-assistant@sha256:7dd6a7be56fde6baf94634e8223717c0031344f5eebb8287766729d334c966dd`
- SD: commit `c454217dd8ad70772d7f88eaebafb41bb283c27f`, [CI 46914582126](https://github.com/Glazounov-AI/ai-it-service-desk/actions/runs/46914582126), 255 тестов, 1 известное предупреждение, CI 5.95 с, локально 21.10 с.
- `ghcr.io/glazounov-ai/ai-it-service-desk@sha256:bbef9b5355d9194034587debb9eef818d14d400ed2d7566ff9a744fc82f6daca`
- Всего 372 теста по последним отдельным регрессиям, не один общий прогон. Версии приложений ещё не релизные теги. Пакет SD 1.0.0 независим от версии приложения. SHA256 нового скачанного ZIP ещё требует подтверждения на хосте.

## P3.3 — доказательства

Среда Windows Docker Desktop, Linux containers, отдельная сеть f6a-p33-test, volumes rag-p33-data/sd-p33-data, loopback 9996/9997. Исходные образы rag-assistant:f6a-p21-d58 и ai-it-service-desk:f6a-p1. Обновление на RAG digest выше и SD digest sha256:c327c31fb34fd5af0d75fec136ef295dd8da38001af83a4effd85cc92bdd249a; откат и повторное обновление. D59 затем установлен отдельным SD digest выше. Откат проверен для исходной пары GHCR, не для D59 отдельно.

Источник: F6A_P33_results.zip (10 JSON, хранить вне Git). Программное сравнение parsed JSON: baseline.json == after_update.json == after_rollback.json == after_second_update.json. baseline_retrieval.json == after_update_retrieval.json (2 чанка, 607 символов, 7 embedding tokens). Контрольная сессия awaiting_result, revision 1. По журналам пользователя: Bob 404, readiness 200, коллекции 15/135/33, обновлено 0 документов при каждом переключении. Локальная консультация KB-007: 0 токенов. Межсервисный /generate HTTP 200, 4227.4 ms server HTTP, 784 input + 34 output. Рабочие контейнеры не пересоздавались; health RAG и identity SD подтверждены, остальные контейнеры наблюдались running, не функционально протестированы.

D59: развёрнутый результат не распознавался до и после обновления; короткий ответ продвинул диагностику. Исправление: общий контекстный parser, без изменения API/БД/RAG. D59_fixed_version.json: revision 2, KB-007:1 completed/not_resolved, evidence_message_id 13, KB-007:2 suggested, unrecognized_replies 0, rules confidence 1.0, diagnostic_preflight, generation_http_status null, usage пусто. Исходный сценарий закрыт; произвольные перефразирования не гарантированы. Отдельная HTTP-проверка других формулировок не проводилась, покрытие — автоматические тесты.

## Остаточные риски и следующие этапы

F6B: Linux VPS load, p95/max, реальные AI и контролируемые отказы, изолированное сравнение SQLite WAL FULL и PostgreSQL с одинаковыми операциями/транзакциями/нагрузкой/гарантиями durability; D39/D42/D49 открыты. PostgreSQL не внедрён. F6C: согласованное окно миграции, HTTPS, права Linux, off-host backup/restore, rotation, измерение RPO/RTO, release acceptance. F7: экономика, неизвестные расходы D43, тарифы и резерв. F8: защита. Не считать локальный GO production acceptance.
