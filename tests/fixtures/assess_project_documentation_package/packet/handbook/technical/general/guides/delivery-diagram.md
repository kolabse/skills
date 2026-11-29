# Схема доставки заказов

Контракт `ORDERS-02` задаёт четыре попытки всего. Ключ дедупликации — `event_id`.

```mermaid
flowchart LR
  portal -->|ORDERS-02| orders --> worker
  worker -->|"неудача попытки 1, 2 или 3"| retry["orders.retry"]
  retry -->|"асинхронно через 10, 30 или 90 с соответственно"| worker
  worker -->|"неудача попытки 4"| dead["orders.dead"]
```

[Инструкция дежурного](on-call.md) · [Реестр связей](delivery-register.md)
