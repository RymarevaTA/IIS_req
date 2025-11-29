import random
import time

import requests
import logging
import os
PREDICTION_HOST = os.getenv("PREDICTION_SERVICE_HOST", "localhost")
PREDICTION_PORT = int(os.getenv("PREDICTION_SERVICE_PORT", "8000"))

BASE_URL = f"http://{PREDICTION_HOST}:{PREDICTION_PORT}"
PREDICT_ENDPOINT = "/api/prediction/{item_id}"


AGE_MIN = 15
AGE_MAX = 18

STUDY_TIME_MIN = 0.0
STUDY_TIME_MAX = 20.0

ABSENCES_MIN = 0
ABSENCES_MAX = 30

GENDER_VALUES = ["Male", "Female"]

ETHNICITY_VALUES = [
    "Caucasian",
    "African American",
    "Asian",
    "Other",
]

PARENTAL_EDUCATION_VALUES = [
    "None",
    "High School",
    "Some College",
    "Bachelor's",
    "Higher",
]

YES_NO_VALUES = ["Yes", "No"]

PARENTAL_SUPPORT_VALUES = [
    "None",
    "Low",
    "Moderate",
    "High",
    "Very High",
]

GRADE_CLASS_VALUES = ["A", "A", "D", "F", "C", "B"]


def generate_random_features() -> dict:
    features = {
        "Age": random.randint(AGE_MIN, AGE_MAX),
        "Gender": random.choice(GENDER_VALUES),
        "Ethnicity": random.choice(ETHNICITY_VALUES),
        "ParentalEducation": random.choice(PARENTAL_EDUCATION_VALUES),
        "StudyTimeWeekly": round(random.uniform(STUDY_TIME_MIN, STUDY_TIME_MAX), 2),
        "Absences": random.randint(ABSENCES_MIN, ABSENCES_MAX),
        "Tutoring": random.choice(YES_NO_VALUES),
        "ParentalSupport": random.choice(PARENTAL_SUPPORT_VALUES),
        "Extracurricular": random.choice(YES_NO_VALUES),
        "Sports": random.choice(YES_NO_VALUES),
        "Music": random.choice(YES_NO_VALUES),
        "Volunteering": random.choice(YES_NO_VALUES),
        "GradeClass": random.choice(GRADE_CLASS_VALUES),
    }
    return features


def send_prediction_request(item_id: int, features: dict) -> None:
    url = BASE_URL + PREDICT_ENDPOINT.format(item_id=item_id)
    print(f"[{item_id}] Отправляем запрос на {url}")

    try:
        resp = requests.post(url, json=features, timeout=5)
        print(f"[{item_id}] status={resp.status_code}")
        try:
            print(f"[{item_id}] response JSON: {resp.json()}")
        except ValueError:
            print(f"[{item_id}] raw response: {resp.text}")
    except requests.RequestException as e:
        print(f"[{item_id}] Ошибка при запросе: {e}")


def main():
    item_id = 0
    while True:
        item_id += 1
        features = generate_random_features()

        print(f"\n-- Запрос #{item_id} --")
        print("Отправляем признаки:", features)

        send_prediction_request(item_id, features)

        delay = random.uniform(0, 5)
        print(f"Ждём {delay:.2f} сек...")
        time.sleep(delay)


if __name__ == "__main__":
    main()
