# Мониторинг ML-сервиса на FastAPI в Docker

**Используемые технологии:**

- `Python`, `FastAPI`, `Pydantic` — реализация API с ручками получения данных
- `scikit-learn`, `AutoFeat`, `MLflow` — подготовка и логгирование модели
- `Docker`, `docker-compose` — контейнеризация и инфраструктура, запуск через оркестратор
- `Prometheus`, `Grafana` — мониторинг и визуализация метрик
- `pandas`, `httpx`, `uvicorn`, `joblib`, `prometheus_client` — утилиты

# **Предсказание итоговой оценки на основе демографических и поведенческих характеристик студентов**  
https://www.kaggle.com/datasets/rabieelkharoua/students-performance-dataset
## **Настройка проекта**  

### Клонирование репозитория 
```bash
git clone https://github.com/RymarevaTA/IIS_req.git
``` 
```bash
cd IIS_req
```

### Создание и активация виртуального окружения
```bash
python -m venv .venv_iis
```
- **Linux/macOS**:  
  ```bash
  source .venv_iis/bin/activate
  ```
- **Windows**:  
  ```bash
  .venv_iis/Scripts/activate
  ```

### Установка зависимостей 
```bash
pip install -r requirements.txt
```

## **Первичный анализ данных**  

**Ключевые этапы анализа (Students Performance, регрессия по `GPA`):**  
- **Очистка данных:** выполнена проверка и удаление дубликатов (при наличии); удалены записи вне доменных диапазонов (**Age**: 15–18, **StudyTimeWeekly**: 0–20, **Absences**: 0–30, **GPA**: 0–4); пропуски обработаны устойчиво — медиана для числовых и мода для категориальных (если встречались).  
- **Категориальные признаки:** числовые коды приведены к типу `category` и к человеко-читаемым меткам (`Gender`, `Ethnicity`, `ParentalEducation`, `Tutoring`, `ParentalSupport`, `Extracurricular`, `Sports`, `Music`, `Volunteering`).  
- **Целевая переменная:** выбрана `GPA` (регрессия); `GradeClass` использован только как справочная стратификация.

**Графические закономерности:**  
- **Распределение `GPA`** адекватно в диапазоне [0–4]; при рассмотрении `GradeClass` возможен дисбаланс по классам (информативно, но не таргет).  
- **Учебная нагрузка:** больший `StudyTimeWeekly` связан с более высоким `GPA` (положительная зависимость).  
- **Посещаемость:** рост `Absences` ассоциирован со снижением `GPA` (отрицательная зависимость).  
- **Социальный контекст:** более высокие уровни `ParentalEducation` и `ParentalSupport` связаны с более высоким `GPA`.  
- **Гендер:** различия умеренные; для подтверждения уместны статистические тесты (t-test/Kruskal-Wallis).

**Результат:**  
- Получен чистый датасет с корректными типами столбцов (включая категориальные) и сохранён для дальнейшего моделирования (pickle — для сохранения dtypes).

## **Запуск MLflow**

Для логирования и отслеживания экспериментов используется MLflow.  
Чтобы запустить MLflow UI:

1. Перейдите в директорию `mlflow/`:
   ```bash
   cd mlflow
   ```

2. Запустите bash-скрипт:
   ```bash
   bash run_mlflow.sh
   ```

3. Интерфейс будет доступен по адресу: [http://127.0.0.1:5000](http://127.0.0.1:5000)

---

## **Результаты исследования**

**Лучшая модель:**  
Модель, показавшая наилучшее качество — `CatBoostRegressor`, обученная на исходных признаках датасета.

**Качество модели на тестовой выборке:**  
- MAE: `0.148`  
- R^2: `0.953`  
- MSE: `0.038`

**Параметры модели (оптимизированные через Optuna):**
- `iterations=338`
- `depth=5`
- `learning_rate=0.058`
- `l2_leaf_reg=5.057`
- `random_strength=0.473`
- `bagging_temperature=0.599`

**run_id финальной модели (Production):**
```
Name experiment: catboost_best_fullfit
Run ID: c7cc5bdb868b4cca9a27464695b3dcf0
```

**Модель зарегистрирована как `gpa_rf `, версия `4`**
и переведена в стадию `Production`.

---

## **Описание сервиса машинного обучения**

В директории `services/ml_service` размещены:

- `main.py` — точка входа FastAPI-сервиса.  
- `api_handler.py` — класс `FastAPIHandler` для загрузки модели и получения предсказаний.  
- `requirements.txt` — зависимости для контейнера.  
- `Dockerfile` — инструкция сборки Docker-образа.  

В директории `services/models`:

- `get_model.py` — скрипт для получения модели из MLflow.  
- `model.pkl` — сериализованная модель с pipeline.

---

## **Сборка и запуск Docker-сервиса**

### Сборка Docker-образа:
```bash
cd services/ml_service
docker build -t student_gpa_service:1 .
```

### Запуск контейнера:
```bash
cd services/ml_service
docker run -p 8000:8000 -v $(pwd)/../models:/models student_gpa_service:1
```

---

## **Проверка работоспособности сервиса**

Перейдите в браузере по адресу:  
[http://localhost:8000/docs](http://localhost:8000/docs)  

Вы увидите Swagger-интерфейс, где можно отправить запрос к endpoint post /api/prediction/{item_id}

Пример запроса:
- **Метод:** `POST /api/prediction/1111`
- **Тело запроса:**
```json
{
  "Age": 18,
  "Gender": "Female",
  "Ethnicity": "Caucasian",
  "ParentalEducation": "High School",
  "StudyTimeWeekly": 18.921512361376628,
  "Absences": 1,
  "Tutoring": "Yes",
  "ParentalSupport": "High",
  "Extracurricular": "Yes",
  "Sports": "Yes",
  "Music": "No",
  "Volunteering": "No"
}
```

- **Пример ответа:**
```json
{
  "item_id": 1111,
  "predict": 3.98
}
```

## Описание сервисов мониторинга

В директории `services/` добавлены:

- **`prometheus/`**
  - `prometheus.yml` — конфиг с target `ml_service:8000`
  - UI: [http://localhost:9090](http://localhost:9090)

- **`grafana/`**
  - `Health check-1764432582026.json` — экспорт дашборда с 5 графиками (services/prometheus/Health check-1764432582026.json)
  - UI: [http://localhost:3000](http://localhost:3000), логин `admin`, пароль `admin`
---

## Запуск проекта через Docker Compose
должен быть смонтирован образ student_gpa_service:2 (из директории ml_service ) и requests_service:1 (из директории requests)
```bash
cd services
docker compose -f compose.yml up --build
```

После запуска:
- ML-сервис: [http://localhost:8000/docs](http://localhost:8000/docs)
- Prometheus: [http://localhost:9090](http://localhost:9090)
- Grafana: [http://localhost:3000](http://localhost:3000)
- pgAdmin: [http://localhost:5050](http://localhost:5050)

---

## Визуализация мониторинга (Prometheus)
### Предсказания модели по батчам
![Предсказания модели по батчам](image_monitoring/hisr_batch.png)

### Количество ошибок при запросах к серверу
![Количество ошибок при запросах к серверу](image_monitoring/count_errors.png)

### Частота запросов к серверу
![Частота запросов к серверу](image_monitoring/rate_requests.png)

## Дашборд мониторинга (Grafana)

![Описание графиков](image_monitoring/health_check_example.png)

Данный дашборд Grafana демонстрирует **многоуровневый мониторинг** системы:

### Уровень 1. Прикладной 
**Request rate**
- **Тип:** Частота запросов
- **Метрика:** `http_requests_total[5m]`
- **Назначение:** Мониторинг нагрузки на сервис
- **Диапазон значений:** 0.7-0.85 запросов в секунду

**Errors**
- **Тип:** Статус ошибок HTTP
- **Метрики:**
  - `http_requests_total{status=~"5.*.*"}` - серверные ошибки (5xx)
  - `http_requests_total{status=~"4.*.*"}` - клиентские ошибки (4xx)
- **Назначение:** Отслеживание качества обслуживания запросов

---

### Уровень 2. Качество работы модели 
**Average predicted GPA**
- **Тип:** Среднее значение предсказаний
- **Метрика:** Кастомная метрика среднего значения предсказаний
- **Назначение:** Мониторинг стабильности выходных значений модели
- **Тренд:** Стабильный на уровне ~2.00

**Prediction distribution (histogram buckets)**
- **Тип:** Распределение предсказаний
- **Метрика:** `prediction_value_bucket` (гистограмма Prometheus)
- **Назначение:** Анализ распределения выходных значений модели
- **Диапазоны:** 0.0, 1.0, 2.0, 3.5, 4.0, 5.5, 6.0
- **Особенности:** Показывает частоту попадания предсказаний в различные интервалы

---

### Уровень 3. Инфраструктурный
**Up-status**
- **Тип:** Статус доступности
- **Метрика:** `up{instance="prediction-service:8000", job="prediction_service"}`
- **Назначение:** Отслеживание доступности инстансов сервиса
- **Виджет:** Статусная панель (1 - доступен, 0 - недоступен)

**Memory of prediction service**
- **Тип:** Использование памяти
- **Метрика:** `process_resident_memory_bytes`
- **Назначение:** Мониторинг потребления оперативной памяти
- **Текущее значение:** 17.7 MB

---

### Как использовать:
- Запросы с ошибками можно отправлять вручную через Swagger UI, чтобы увидеть рост в графиках 4xx/5xx.
- Для проверки модели — использовать `requests`-сервис из лабораторной работы.
