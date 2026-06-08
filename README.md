# Лабораторна робота №3 — MVC + Strategy (lab4)

Веб-додаток Uklon з **випадайкою** для експорту даних через патерн **Strategy** (lab4).

## Запуск

```bash
cd lab2
python main.py

cd ../lab3
pip install -r requirements.txt
python app.py
```

http://127.0.0.1:5000/

## Експорт (Strategy)

Меню **«Експорт (Strategy)»** → вибір:

| Стратегія | Куди йдуть дані |
|-----------|-----------------|
| **Консоль** | Термінал, де запущено `python app.py` (не на сторінку) |
| **Kafka** | Topic `uklon-orders` (потрібен Docker Kafka) |
| **Redis** | Redis + показ рядків на веб-сторінці |
| **Firebase Analytics** | **Тільки веб** — без консолі |

## Docker (Kafka + Redis)

```bash
cd ../lab4
docker compose up -d
```

Або окремо Kafka, як раніше.
