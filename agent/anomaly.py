import numpy as np
from sklearn.ensemble import IsolationForest

MIN_EVENTS_FOR_IF = 10
IF_CONTAMINATION = 0.05
MAX_HISTORY = 50


class BehaviorAnomalyDetector:
    def __init__(self, contamination=IF_CONTAMINATION):
        self.contamination = contamination
        self.history = {}

    def record(self, service, event):
        self.history.setdefault(service, []).append(event)
        if len(self.history[service]) > MAX_HISTORY:
            self.history[service] = self.history[service][-MAX_HISTORY:]

    def flag(self, service, event):
        hist = self.history.get(service, [])
        if len(hist) < MIN_EVENTS_FOR_IF:
            return None
        model = IsolationForest(
            n_estimators=100,
            contamination=self.contamination,
            random_state=42,
        )
        model.fit(np.array(hist))
        pred = model.predict(np.array([event]))[0]
        if pred == -1:
            score = model.score_samples(np.array([event]))[0]
            return {"score": round(float(score), 3), "event": event}
        return None


detector = BehaviorAnomalyDetector()
