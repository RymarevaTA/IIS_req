from fastapi import FastAPI, HTTPException, Request, Response
from typing import Dict, Any
import pickle
import pandas as pd
from specification import StudentFeatures, PredictionResponse
from api_handler import FastAPIHandler
from prometheus_client import Histogram, generate_latest, CONTENT_TYPE_LATEST, Counter

app = FastAPI(title='Student GPA prediction')

model_path = '/models/model.pkl'
handler = FastAPIHandler(model_path)


prediction_histogram = Histogram(
    "student_gpa_prediction",
    "Distribution of GPA predictions",
    buckets=[0.0, 1.0, 2.0, 2.5, 3.0, 3.5, 4.0]
)

requests_total = Counter(
    "prediction_requests_total",
    "Total number of HTTP requests to prediction service",
)

requests_4xx_total = Counter(
    "prediction_requests_4xx_total",
    "Total number of HTTP 4xx responses from prediction service",
)

requests_5xx_total = Counter(
    "prediction_requests_5xx_total",
    "Total number of HTTP 5xx responses from prediction service",
)

# пробный гет запрос
@app.get("/")
async def get_hi():
    """
    Поздороваться по питоновски
    """
    return {"Hello": "World"}

CATEGORICAL_FEATURES = {
    'Gender': ['Male', 'Female'],
    'Ethnicity': ['Caucasian', 'African American', 'Asian', 'Other'],
    'ParentalEducation': ['None', 'High School', 'Some College', "Bachelor's", 'Higher'],
    'Tutoring': ['Yes', 'No'],
    'ParentalSupport': ['None', 'Low', 'Moderate', 'High', 'Very High'],
    'Extracurricular': ['Yes', 'No'],
    'Sports': ['Yes', 'No'],
    'Music': ['Yes', 'No'],
    'Volunteering': ['Yes', 'No']
}

@app.post("/api/prediction/{item_id}", response_model=PredictionResponse)
async def predict_gpa(item_id: int, features: StudentFeatures):
    """
    Предсказать оценку студента по входным признакам
    """
    if item_id == -1:
        raise RuntimeError("Test 500 error for metrics")

    try:
        pred = handler.predict(features.dict())
        pred_value = float(pred)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction failed: {e}")
    prediction_histogram.observe(pred_value)
    return PredictionResponse(item_id=item_id, predict=pred_value)
    
@app.get("/api/features/description")
async def get_features_description():
    """
    Получить описание признаков и их возможных значений
    """
    return {
        "features_description": {
            "Age": "Возраст студента (15-18 лет)",
            "Gender": "Пол студента: Male, Female",
            "Ethnicity": "Этническая принадлежность: Caucasian, African American, Asian, Other", 
            "ParentalEducation": "Образование родителей: None, High School, Some College, Bachelor's, Higher",
            "StudyTimeWeekly": "Время учебы в неделю (0-20 часов)",
            "Absences": "Количество пропусков (0-30)",
            "Tutoring": "Репетиторство: Yes, No",
            "ParentalSupport": "Поддержка родителей: None, Low, Moderate, High, Very High",
            "Extracurricular": "Внеучебная активность: Yes, No",
            "Sports": "Занятия спортом: Yes, No",
            "Music": "Занятия музыкой: Yes, No", 
            "Volunteering": "Волонтерство: Yes, No"
        },
        "validation_rules": {
            "Age": "15-18",
            "StudyTimeWeekly": "0-20 часов", 
            "Absences": "0-30 пропусков"
        },
        "categorical_values": CATEGORICAL_FEATURES
    }

@app.get("/api/features/example")
async def get_features_example():
    """
    Получить пример валидных данных для тестирования
    """
    return {
        "Age": 16,
        "Gender": "Female",
        "Ethnicity": "Caucasian",
        "ParentalEducation": "Bachelor's",
        "StudyTimeWeekly": 10.5,
        "Absences": 5,
        "Tutoring": "No",
        "ParentalSupport": "Moderate",
        "Extracurricular": "Yes",
        "Sports": "No",
        "Music": "Yes",
        "Volunteering": "No"
    }

@app.get("/metrics")
async def metrics() -> Response:
    data = generate_latest()
    return Response(content=data, media_type=CONTENT_TYPE_LATEST)

@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    try:
        response = await call_next(request)
    except Exception:
        requests_total.inc()
        requests_5xx_total.inc()
        raise
    status = response.status_code
    requests_total.inc()
    if 400 <= status < 500:
        requests_4xx_total.inc()
    elif 500 <= status < 600:
        requests_5xx_total.inc()
    return response