FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r requirements.txt
COPY send_requests.py /app/send_requests.py

ENV PREDICTION_SERVICE_HOST=prediction_service
ENV PREDICTION_SERVICE_PORT=8000

CMD ["python", "send_requests.py"]

# команды по запуску
# docker build -t requests_service:1 .
# docker run --rm --name requests_service --network some_network requests_service:1
#
# для локального запуска
# docker run --rm --name requests_service \
#   -e PREDICTION_SERVICE_HOST=host.docker.internal \
#   -e PREDICTION_SERVICE_PORT=8000 \
#   requests_service:1
