# Round Robin Todo Proxy + Prometheus

Сървисът връща `todos` чрез Round Robin между:
- `https://jsonplaceholder.typicode.com/todos`
- `https://dummyjson.com/todos`

## Какво е реализирано

1. Round Robin избор на backend при всяка заявка към `/todos`
2. Prometheus Counter метрика:
   - `backend_requests_total{backend_url="<url>"}`
3. HTTP endpoint за метрики:
   - `/metrics`
4. JSON логове (stdout)
5. Docker Compose с инстанция на Prometheus

## Стартиране

```bash
docker compose up --build -d
```

## Тест

Изпратете няколко заявки към приложението:

```bash
curl http://localhost:8000/todos
curl http://localhost:8000/todos
curl http://localhost:8000/todos
```

Проверка на метрики:

```bash
curl http://localhost:8000/metrics
```

## Prometheus UI

Отворете:
- `http://localhost:9090`

Примерна заявка:

```text
backend_requests_total
```

За визуализация на Counter:
1. Въведете `backend_requests_total` в Prometheus expression input
2. Натиснете **Execute**
3. Превключете на **Graph**
4. Направете screenshot
