
import os
import joblib
import numpy as np
import shap

from typing import Literal, Optional
from fastapi import FastAPI
from pydantic import BaseModel, Field

from app.security import hash_vpa, encrypt_sensitive_data
from app.intent_verifier import verify_intent


app = FastAPI(title="UPI Fraud Shield - FinTech Security Engine")

XGB_PATH = "models/xgboost_fraud_model.pkl"
ISO_PATH = "models/isolation_forest.pkl"

if os.path.exists(XGB_PATH) and os.path.exists(ISO_PATH):
    xgb_model = joblib.load(XGB_PATH)
    iso_model = joblib.load(ISO_PATH)
    explainer = shap.TreeExplainer(xgb_model)
else:
    xgb_model, iso_model, explainer = None, None, None


# --------------------------------------------------
# EXISTING TRANSACTION SCREENING
# --------------------------------------------------

class SecureTransactionInput(BaseModel):
    vpa_sender: str
    vpa_receiver: str
    amount: float = Field(ge=0)
    account_age_days: int = Field(ge=0)
    tx_count_last_5min: int = Field(ge=0)
    failed_pin_attempts: int = Field(ge=0)


# --------------------------------------------------
# NEW INTENT VERIFICATION INPUT SCHEMAS
# --------------------------------------------------

class UserIntentInput(BaseModel):
    goal: Literal[
        "receive_money",
        "receive_refund",
        "pay_merchant",
        "send_money",
        "verify_request",
    ]
    expected_direction: Literal["incoming", "outgoing"]
    expected_amount: Optional[float] = Field(default=None, ge=0)
    expected_recipient: Optional[str] = None


class CommunicationInput(BaseModel):
    channel: Literal["call", "sms", "other"] = "other"
    claim: Optional[str] = None


class PaymentActionInput(BaseModel):
    direction: Literal["incoming", "outgoing"]
    amount: Optional[float] = Field(default=None, ge=0)
    recipient: Optional[str] = None


class IntentVerificationInput(BaseModel):
    user_intent: UserIntentInput
    communication: CommunicationInput
    payment: PaymentActionInput


# --------------------------------------------------
# HOME
# --------------------------------------------------

@app.get("/")
def home():
    return {
        "status": "Online",
        "engine": "XGBoost + Isolation Forest + SHAP + Intent Verification",
        "endpoints": [
            "/api/v1/screen-transaction",
            "/api/v1/verify-intent",
            "/docs",
        ],
    }


# --------------------------------------------------
# EXISTING TRANSACTION RISK ENDPOINT
# --------------------------------------------------

@app.post("/api/v1/screen-transaction")
def screen_transaction(tx: SecureTransactionInput):

    hashed_sender = hash_vpa(tx.vpa_sender)
    hashed_receiver = hash_vpa(tx.vpa_receiver)

    encrypted_payload = encrypt_sensitive_data(
        f"Amount:{tx.amount}|Receiver:{tx.vpa_receiver}"
    )

    features = np.array([[
        tx.amount,
        tx.account_age_days,
        tx.tx_count_last_5min,
        tx.failed_pin_attempts,
    ]])

    if xgb_model is not None and iso_model is not None:
        prob_score = float(
            xgb_model.predict_proba(features)[0][1]
        ) * 100

        anomaly_flag = int(iso_model.predict(features)[0] == -1)

        final_risk = int(min(prob_score + anomaly_flag * 15, 99))

        shap_vals = explainer.shap_values(features)[0]

        labels = [
            "Transaction Amount",
            "Account Age",
            "5-Min Velocity",
            "Failed PIN Attempts",
        ]

        explanations = [
            {
                "factor": labels[i],
                "risk_impact": round(float(shap_vals[i]), 3),
            }
            for i in range(len(labels))
        ]

        explanations.sort(
            key=lambda x: abs(x["risk_impact"]),
            reverse=True,
        )

    else:
        final_risk, anomaly_flag, explanations = 50, 0, []

    if final_risk < 30:
        status, action = "LOW_RISK", "APPROVE TRANSACTION"
    elif final_risk < 65:
        status, action = (
            "MEDIUM_RISK",
            "STEP-UP 2FA / BIOMETRIC CHALLENGE",
        )
    else:
        status, action = (
            "HIGH_RISK",
            "BLOCK, FREEZE VPA & LOG TO RBIH FRAUD REGISTRY",
        )

    return {
        "risk_score": final_risk,
        "risk_status": status,
        "recommended_action": action,
        "privacy_protected": {
            "hashed_sender_vpa": hashed_sender,
            "hashed_receiver_vpa": hashed_receiver,
            "encrypted_token": encrypted_payload[:24] + "...",
        },
        "anomaly_detected": bool(anomaly_flag),
        "explainable_ai": explanations,
    }


# --------------------------------------------------
# NEW PAYMENT INTENT VERIFICATION ENDPOINT
# --------------------------------------------------

@app.post("/api/v1/verify-intent")
def verify_payment_intent(payload: IntentVerificationInput):

    result = verify_intent(payload.dict())

    return {
        "engine": "Intent Consistency Verifier",
        **result,
    }
