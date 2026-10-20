import os
import joblib
import numpy as np
import pandas as pd
from xgboost import XGBClassifier
from sklearn.ensemble import IsolationForest

print("🔄 Generating synthetic UPI payment training dataset...")
np.random.seed(42)
n_samples = 15000

amount = np.random.exponential(scale=3500, size=n_samples) + 10
account_age_days = np.random.randint(0, 365, size=n_samples)
tx_count_last_5min = np.random.poisson(lam=2, size=n_samples)
failed_pin_attempts = np.random.choice([0, 1, 2, 3], size=n_samples, p=[0.85, 0.10, 0.04, 0.01])

# Target generation logic
fraud_prob = (
    (amount > 20000) * 0.30 +
    (account_age_days < 5) * 0.35 +
    (tx_count_last_5min > 7) * 0.30 +
    (failed_pin_attempts >= 2) * 0.40
)
fraud_prob = np.clip(fraud_prob, 0.01, 0.98)
is_fraud = np.random.binomial(1, fraud_prob)

X = pd.DataFrame({
    'amount': amount,
    'account_age_days': account_age_days,
    'tx_count_last_5min': tx_count_last_5min,
    'failed_pin_attempts': failed_pin_attempts
})
y = is_fraud

# 1. Train XGBoost Model
print("⚙️ Training XGBoost Classifier...")
xgb_model = XGBClassifier(n_estimators=120, max_depth=4, learning_rate=0.08, random_state=42)
xgb_model.fit(X, y)

# 2. Train Isolation Forest (Unsupervised Anomaly Detector)
print("⚙️ Training Isolation Forest Anomaly Detector...")
iso_forest = IsolationForest(contamination=0.05, random_state=42)
iso_forest.fit(X)

# Save both model files
os.makedirs("models", exist_ok=True)
joblib.dump(xgb_model, "models/xgboost_fraud_model.pkl")
joblib.dump(iso_forest, "models/isolation_forest.pkl")

print("✅ Both XGBoost & Isolation Forest models successfully trained & saved to 'models/'!")