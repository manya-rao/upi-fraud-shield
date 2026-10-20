
from app.intent_verifier import verify_intent


scenario = {
    "user_intent": {
        "goal": "receive_refund",
        "expected_direction": "incoming",
        "expected_amount": 2000,
        "expected_recipient": "Merchant A",
    },
    "communication": {
        "channel": "sms",
        "claim": "refund_ready",
    },
    "payment": {
        "direction": "outgoing",
        "amount": 2000,
        "recipient": "Merchant A",
    },
}

result = verify_intent(scenario)

print("Status:", result["status"])
print("Risk level:", result["risk_level"])
print("Risk score:", result["risk_score"])

for reason in result["reasons"]:
    print("-", reason)

print("Action:", result["recommended_action"])
