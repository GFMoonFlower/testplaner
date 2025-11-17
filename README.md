# Планировщик загрузки тестовых стендов

Система планирования и управления загрузкой тестовых стендов для тестирования батарей.

## Возможности

- ✅ Автоматическое планирование заказов с учетом рабочего времени (Пн-Пт 08:00-17:00)
- ✅ Расчет времени тестирования по формулам (заряд, разряд, хранение)
- ✅ Управление 60 тестерами (52x 60V100A, 8x 120V50A)
- ✅ Поддержка приоритетов заказов
- ✅ Перепланирование с учетом приоритетов
- ✅ WebSocket для live-обновлений
- ✅ Экспорт отчетов в CSV
- ✅ Streamlit UI с Gantt-диаграммой
- ✅ REST API с автодокументацией

## Технологии

- **Backend**: FastAPI, SQLAlchemy, SQLite
- **Frontend**: Streamlit, Plotly
- **Тесты**: Pytest

## Быстрый старт

### 1. Запуск на Replit

Проект автоматически запустится при открытии в Replit.

### 2. Инициализация данных

1. Откройте Streamlit UI
2. В боковой панели нажмите "Инициализировать БД"
3. Затем нажмите "Загрузить тестовые данные"

Будут созданы:
- 52 тестера 60V100A
- 8 тестеров 120V50A
- 5 демонстрационных заказов

### 3. Использование

**Streamlit UI**: Основной интерфейс для работы
- Создание заказов
- Просмотр тестеров
- Визуализация расписания
- Экспорт отчетов

**FastAPI Docs**: http://localhost:3000/docs
- REST API документация
- Тестирование endpoints

## API Endpoints

### Тестеры
- `POST /testers` - Добавить тестер
- `GET /testers` - Список тестеров
- `POST /testers/{id}/set_maintenance` - Установить статус обслуживания

### Заказы
- `POST /orders` - Создать заказ (автоматическое планирование)
- `GET /orders` - Список заказов
- `GET /orders/{id}` - Детали заказа
- `POST /orders/{id}/cancel` - Отменить заказ

### Назначения
- `GET /assignments` - Список назначений
- `POST /assignments/{id}/complete` - Завершить назначение
- `POST /assignments/replan` - Полное перепланирование

### Отчеты
- `GET /reports/order/{id}/csv` - Экспорт заказа в CSV
- `GET /reports/schedule/csv` - Экспорт расписания в CSV

## Примеры использования

### Создание заказа (curl)

```bash
curl -X POST "http://localhost:3000/orders" \
  -H "Content-Type: application/json" \
  -d '{
    "customer": "ACME Corp",
    "model": "Pack-X1",
    "cell_type": "Li-ion",
    "capacity_Ah": 3.0,
    "I_charge": 1.0,
    "I_discharge": 1.0,
    "quantity": 10,
    "priority": 100
  }'
```

### Просмотр назначений

```bash
curl "http://localhost:3000/assignments?order_id=1"
```

### Перепланирование

```bash
curl -X POST "http://localhost:3000/assignments/replan"
```

## Алгоритм планирования

1. **Расчет времени тестирования**:
   - T_charge = (capacity_Ah / I_charge) × 60 × k_CV
   - T_discharge = (capacity_Ah / I_discharge) × 60
   - T_storage = (0.5 × capacity_Ah / I_charge) × 60
   - T_single = T_charge + 20 + T_discharge + 20 + T_storage
   - T_effective = T_single + 4 (минуты на смену)

2. **Распределение**:
   - Выбор совместимых тестеров (по напряжению/току)
   - Greedy алгоритм: назначение на ближайший свободный стенд
   - Учет рабочих часов (08:00-17:00, Пн-Пт)
   - Автоматический перенос на следующий рабочий день

3. **Приоритеты**:
   - Меньшее число = выше приоритет
   - Перепланирование учитывает приоритеты

## Структура проекта

```
.
├── app/
│   ├── __init__.py
│   ├── main.py          # FastAPI приложение
│   ├── config.py        # Конфигурация
│   ├── database.py      # SQLAlchemy setup
│   ├── models.py        # Модели БД
│   ├── schemas.py       # Pydantic схемы
│   ├── crud.py          # CRUD операции
│   ├── scheduler.py     # Алгоритм планирования
│   ├── utils.py         # WebSocket manager
│   ├── seed.py          # Тестовые данные
│   └── api/
│       ├── testers.py
│       ├── orders.py
│       ├── assignments.py
│       └── reports.py
├── tests/
│   └── test_scheduler.py
├── streamlit_app.py     # Streamlit UI
├── requirements.txt
└── README.md
```

## Тестирование

```bash
pytest tests/ -v
```

## Разработка

### Запуск локально

```bash
# Backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 3000

# Streamlit (в отдельном терминале)
streamlit run streamlit_app.py --server.port 8501
```

## Будущие улучшения

- [ ] JWT авторизация с ролями (admin, manager, operator)
- [ ] React фронтенд с профессиональной Gantt-диаграммой
- [ ] Оптимизация алгоритма планирования
- [ ] Система уведомлений
- [ ] Дашборд с аналитикой эффективности
- [ ] Миграция на PostgreSQL для продакшена

## Лицензия

MIT
