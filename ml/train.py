
import hashlib
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# ==========================================
# 1. PROJECT CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]

RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
MODELS_DIR = BASE_DIR / "models"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
MODELS_DIR.mkdir(parents=True, exist_ok=True)

# ==========================================
# 2. LOAD DATASETS
# ==========================================

generation = pd.read_csv(
    RAW_DIR / "Plant_1_Generation_Data.csv"
)

weather = pd.read_csv(
    RAW_DIR / "Plant_1_Weather_Sensor_Data.csv"
)

# ==========================================
# 3. DATA PREPROCESSING
# ==========================================

generation["DATE_TIME"] = pd.to_datetime(
    generation["DATE_TIME"],
    format="%d-%m-%Y %H:%M"
)

weather["DATE_TIME"] = pd.to_datetime(
    weather["DATE_TIME"],
    format="%Y-%m-%d %H:%M:%S"
)

generation = generation.rename(
    columns={"SOURCE_KEY": "INVERTER_ID"}
)

weather = weather.drop(columns=["SOURCE_KEY"])

# Merge generation and weather records
df = pd.merge(
    generation,
    weather,
    on=["DATE_TIME", "PLANT_ID"],
    how="inner",
    validate="many_to_one"
)

print("Generation records:", len(generation))
print("Matched records:", len(df))

df = df.dropna().drop_duplicates()

df = df.sort_values(
    ["DATE_TIME", "INVERTER_ID"]
).reset_index(drop=True)

# Save complete processed dataset
df.to_csv(
    PROCESSED_DIR / "solar_plant_data.csv",
    index=False
)

# Focus ML experiments on daylight observations
df = df[df["IRRADIATION"] > 0].copy()

print("Daylight dataset shape:", df.shape)

# ==========================================
# 4. FEATURE SELECTION
# ==========================================

FEATURES = [
    "IRRADIATION",
    "AMBIENT_TEMPERATURE",
    "MODULE_TEMPERATURE"
]

TARGET = "AC_POWER"

ANOMALY_FEATURES = FEATURES + [TARGET]

# ==========================================
# 5. CHRONOLOGICAL TRAIN-TEST SPLIT
# ==========================================

timestamps = df["DATE_TIME"].drop_duplicates()

split_index = int(len(timestamps) * 0.8)
cutoff = timestamps.iloc[split_index]

train = df[df["DATE_TIME"] < cutoff].copy()
test = df[df["DATE_TIME"] >= cutoff].copy()

X_train = train[FEATURES]
y_train = train[TARGET]

X_test = test[FEATURES]
y_test = test[TARGET]

print("\nTraining records:", len(train))
print("Testing records:", len(test))
print("Split timestamp:", cutoff)

# ==========================================
# 6. SUPERVISED LEARNING
# LINEAR REGRESSION
# ==========================================

regression_model = LinearRegression()

regression_model.fit(X_train, y_train)

predictions = regression_model.predict(X_test)

# Model evaluation
mae = mean_absolute_error(y_test, predictions)

rmse = np.sqrt(
    mean_squared_error(y_test, predictions)
)

r2 = r2_score(y_test, predictions)

print("\n===== LINEAR REGRESSION =====")
print("MAE:", round(mae, 4))
print("RMSE:", round(rmse, 4))
print("R2 Score:", round(r2, 4))

print("\nLearned coefficients:")
for feature, coefficient in zip(
    FEATURES, regression_model.coef_
):
    print(feature, ":", coefficient)

# ==========================================
# 7. UNSUPERVISED LEARNING
# ISOLATION FOREST
# ==========================================

anomaly_model = IsolationForest(
    n_estimators=100,
    contamination=0.05,
    random_state=42
)

anomaly_model.fit(train[ANOMALY_FEATURES])

anomaly_predictions = anomaly_model.predict(
    test[ANOMALY_FEATURES]
)

# -1 represents anomaly
#  1 represents normal observation

test["ANOMALY"] = anomaly_predictions == -1

test["EXPECTED_AC_POWER"] = predictions

test["POWER_RESIDUAL"] = (
    test["AC_POWER"] - test["EXPECTED_AC_POWER"]
)

print("\n===== ISOLATION FOREST =====")
print("Test observations:", len(test))
print("Anomalies:", int(test["ANOMALY"].sum()))

print(
    "Anomaly percentage:",
    round(test["ANOMALY"].mean() * 100, 2)
)

# ==========================================
# 8. SAVE TRAINED MODELS
# ==========================================

joblib.dump(
    regression_model,
    MODELS_DIR / "regression.joblib"
)

joblib.dump(
    anomaly_model,
    MODELS_DIR / "isolation_forest.joblib"
)

# Regenerate checksums only for artifacts created by this training run.
manifest = {
    name: hashlib.sha256((MODELS_DIR / name).read_bytes()).hexdigest()
    for name in ("isolation_forest.joblib", "regression.joblib")
}
(MODELS_DIR / "sha256.json").write_text(json.dumps(manifest, indent=2) + "\n")

# Save analysis results for the AI application
test.to_csv(
    PROCESSED_DIR / "analysis_results.csv",
    index=False
)

print("\n===== TRAINING COMPLETED =====")
print("Regression model saved.")
print("Isolation Forest model saved.")
print("Analysis results saved.")
