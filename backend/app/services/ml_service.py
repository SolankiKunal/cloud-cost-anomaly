from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[3]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


from ml.src.model_loader import (
    load_forecaster,
    load_anomaly_detector,
)


class MLService:

    def __init__(self):
        self.forecaster = None
        self.anomaly_detector = None

    def load_forecaster_model(self):
        if self.forecaster is None:
            self.forecaster = load_forecaster()

        return self.forecaster

    def load_anomaly_model(self):
        if self.anomaly_detector is None:
            self.anomaly_detector = load_anomaly_detector()

        return self.anomaly_detector

    def predict_cost(self, features):
        model = self.load_forecaster_model()

        prediction = model.predict(features)

        return float(prediction[0])

    def detect_anomaly(self, features):
        model = self.load_anomaly_model()

        prediction = model.predict(features)
        decision_score = model.decision_function(features)

        return {
            "is_anomaly": bool(
                prediction[0] == -1
            ),
            "anomaly_score": float(
                -decision_score[0]
            ),
        }


ml_service = MLService()