# SMETA

Локальная система анализа чертежей и расчёта себестоимости.

## Структура
- `smeta-backend/` — расчётный сервис и интеграция с локальной LLM
- `smeta-frontend/` — веб-интерфейс и прокси-сервер
- `docker-compose.yml` — запуск сервисов в Docker

## Запуск
```bash
docker compose up -d --build
```
