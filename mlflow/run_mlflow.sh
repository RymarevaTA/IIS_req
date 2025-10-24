#!/usr/bin/env bash
export MLFLOW_TRACKING_URI=sqlite:///mlflow.db
mlflow ui --backend-store-uri sqlite:///mlflow.db --host 127.0.0.1 --port 5000