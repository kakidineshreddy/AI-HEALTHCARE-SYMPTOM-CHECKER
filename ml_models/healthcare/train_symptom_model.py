from pathlib import Path

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline


ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = ROOT / "data" / "raw" / "healthcare" / "symptom_disease.csv"
ARTIFACT_PATH = ROOT / "backend" / "app" / "artifacts" / "healthcare_model.joblib"


def main() -> None:
    df = pd.read_csv(DATA_PATH)
    symptom_col = "symptoms" if "symptoms" in df.columns else df.columns[0]
    label_col = "disease" if "disease" in df.columns else df.columns[-1]
    x_train, x_test, y_train, y_test = train_test_split(
        df[symptom_col].astype(str),
        df[label_col].astype(str),
        test_size=0.2,
        stratify=df[label_col].astype(str),
        random_state=42,
    )
    pipeline = Pipeline(
        steps=[
            ("vectorizer", TfidfVectorizer(ngram_range=(1, 2), min_df=2)),
            ("model", RandomForestClassifier(n_estimators=300, class_weight="balanced", random_state=42)),
        ]
    )
    pipeline.fit(x_train, y_train)
    print(classification_report(y_test, pipeline.predict(x_test)))
    ARTIFACT_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(
        {
            "vectorizer": pipeline.named_steps["vectorizer"],
            "model": pipeline.named_steps["model"],
            "labels": list(pipeline.named_steps["model"].classes_),
        },
        ARTIFACT_PATH,
    )


if __name__ == "__main__":
    main()

