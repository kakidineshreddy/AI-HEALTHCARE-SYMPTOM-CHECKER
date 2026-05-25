from pathlib import Path

import joblib
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler


ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = ROOT / "data" / "raw" / "fraud" / "creditcard.csv"
ARTIFACT_PATH = ROOT / "backend" / "app" / "artifacts" / "fraud_models.joblib"


def main() -> None:
    df = pd.read_csv(DATA_PATH)
    y = df["Class"]
    x = pd.DataFrame(
        {
            "amount": df["Amount"],
            "hour": ((df["Time"] // 3600) % 24) if "Time" in df.columns else 12,
            "device_age_days": 90,
            "failed_attempts": 0,
        }
    )
    x_train, x_test, y_train, y_test = train_test_split(x, y, test_size=0.2, stratify=y, random_state=42)
    scaler = StandardScaler()
    x_train_scaled = scaler.fit_transform(x_train)
    x_test_scaled = scaler.transform(x_test)

    classifier = LogisticRegression(max_iter=2000, class_weight="balanced")
    classifier.fit(x_train_scaled, y_train)
    isolation = IsolationForest(contamination=float(y_train.mean()), random_state=42)
    isolation.fit(x_train_scaled)

    print(classification_report(y_test, classifier.predict(x_test_scaled)))
    ARTIFACT_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(
        {
            "feature_columns": list(x.columns),
            "scaler": scaler,
            "classifier": classifier,
            "isolation_forest": isolation,
        },
        ARTIFACT_PATH,
    )


if __name__ == "__main__":
    main()
