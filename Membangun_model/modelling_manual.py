import mlflow
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, r2_score

mlflow.set_tracking_uri("http://127.0.0.1:5000")
mlflow.set_experiment("Kriteria2_RF_Manual")

df = pd.read_csv('../ai_student_impact.csv')
target_col = 'Skill_Retention_Score'
X = df.drop(columns=[target_col])
y = df[target_col]
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

with mlflow.start_run(run_name="Manual_Run"):
    mlflow.log_param("n_estimators", 100)
    mlflow.log_param("max_depth", "None")
    mlflow.log_param("min_samples_split", 2)
    mlflow.log_param("min_samples_leaf", 1)
    mlflow.log_param("max_features", 1.0)
    mlflow.log_param("random_state", 42)
    mlflow.log_param("criterion", "squared_error")
    mlflow.log_param("bootstrap", True)
    mlflow.log_param("oob_score", False)
    mlflow.log_param("warm_start", False)
    mlflow.log_param("ccp_alpha", 0.0)
    mlflow.log_param("max_samples", "None")
    mlflow.log_param("n_jobs", "None")

    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)
    predictions = model.predict(X_test)

    mse = mean_squared_error(y_test, predictions)
    r2 = r2_score(y_test, predictions)
    mlflow.log_metric("mse", mse)
    mlflow.log_metric("r2", r2)
    mlflow.sklearn.log_model(model, "model")

    print(f"Proses training manual selesai! MSE={mse:.4f} R2={r2:.4f}")
