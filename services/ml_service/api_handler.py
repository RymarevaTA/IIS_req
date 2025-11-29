import joblib
import numpy as np
import pandas as pd
from typing import Union, List, Dict, Any

class FastAPIHandler:
    def __init__(self, model_path: str):
        self.model = joblib.load(model_path)

    def _to_df(self, features):
        import pandas as pd

        if isinstance(features, pd.DataFrame):
            X = features.copy()
        elif isinstance(features, dict):
            X = pd.DataFrame([features])
        elif isinstance(features, list):
            X = pd.DataFrame(features)
        else:
            raise TypeError("features must be dict | list[dict] | pandas.DataFrame")

        numeric_int = ["Age", "Absences"]
        numeric_float = ["StudyTimeWeekly"]
        categorical = [
            "Gender", "Ethnicity", "ParentalEducation",
            "Tutoring", "ParentalSupport", "Extracurricular",
            "Sports", "Music", "Volunteering", "GradeClass"
        ]

        for col in numeric_int:
            if col in X.columns:
                X[col] = pd.to_numeric(X[col], errors="raise").astype("int64")
        for col in numeric_float:
            if col in X.columns:
                X[col] = pd.to_numeric(X[col], errors="raise").astype("float64")
        for col in categorical:
            if col in X.columns:
                X[col] = X[col].astype("string")

        feature_order = [
            "Age","Gender","Ethnicity","ParentalEducation",
            "StudyTimeWeekly","Absences","Tutoring","ParentalSupport",
            "Extracurricular","Sports","Music","Volunteering","GradeClass"
        ]
        missing = [c for c in feature_order if c not in X.columns]
        if missing:
            raise ValueError(f"Отсутствуют обязательные признаки: {missing}")

        X = X[feature_order]
        return X

    def predict(self, features):
        X = self._to_df(features)
        y = self.model.predict(X)
        if hasattr(y, "tolist"):
            y = y.tolist()
        return round(float(y[0]),2) if isinstance(features, dict) else [float(v) for v in y]