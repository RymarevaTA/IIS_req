FROM python:3.11-slim

COPY . /ml_service

VOLUME ["/models"]

WORKDIR /ml_service

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

RUN pip install --no-cache-dir -r requirements.txt

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]

# команда для сборки образа
# cd services/ml_service
# docker build -t student_gpa_service:1 .
# команда для запуска контейнера
# docker run -p 8000:8000 -v $(pwd)/../models:/models student_gpa_service:1