import mlflow
import mlflow.catboost
import joblib

MLFLOW_TRACKING_URI = "sqlite://////mlflow/mlflow.db"
RUN_ID = "c7cc5bdb868b4cca9a27464695b3dcf0"
MODEL_PATH = "services/models/model.pkl"
ARTIFACT_PATH = "model"

def download_model():
    mlflow.set_tracking_uri(MLFLOW_TRACKING_URI)
    model_uri = f"runs:/{RUN_ID}/{ARTIFACT_PATH}"
    model = mlflow.catboost.load_model(model_uri)
    joblib.dump(model, MODEL_PATH)
    print(f"Model downloaded from MLflow run {RUN_ID} and saved to {MODEL_PATH}")

if __name__ == "__main__":
    download_model()
