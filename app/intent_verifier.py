
from typing import Any


VALID_DIRECTIONS = {"incoming", "outgoing"}
VALID_GOALS = {
    "receive_money",
    "receive_refund",
    "pay_merchant",
    "send_money",
    "verify_request",
}


def verify_intent(payload: dict[str, Any]) -> dict[str, Any]:
    """
    Compare a user's stated goal with communication claims
    and a proposed payment action.

    This is a transparent rule-based prototype, not proof of fraud.
    All monetary directions are relative to the user.
    """

    intent = payload.get("user_intent", {})
    communication = payload.get("communication", {})
    payment = payload.get("payment", {})

    errors = []

    goal = intent.get("goal")
    expected_direction = intent.get("expected_direction")
    expected_amount = intent.get("expected_amount")
    expected_recipient = intent.get("expected_recipient")

    claim = communication.get("claim")
    actual_direction = payment.get("direction")
    actual_amount = payment.get("amount")
    actual_recipient = payment.get("recipient")

    if goal not in VALID_GOALS:
        errors.append("Provide a supported user intent.")

    if expected_direction not in VALID_DIRECTIONS:
        errors.append("Expected direction must be incoming or outgoing.")

    if actual_direction not in VALID_DIRECTIONS:
        errors.append("Payment direction must be incoming or outgoing.")

    if errors:
        return {
            "status": "INVALID_INPUT",
            "risk_level": "UNKNOWN",
            "risk_score": None,
            "intent_match": None,
            "reasons": errors,
            "recommended_action": "Correct the scenario inputs and try again.",
            "disclaimer": "This prototype does not verify real payments.",
        }

    reasons = []
    checks = []
    score = 0

    # Rule 1: Does the payment direction match the user's goal?
    direction_matches = expected_direction == actual_direction

    checks.append({
        "check": "payment_direction",
        "passed": direction_matches,
    })

    if not direction_matches:
        score += 60
        reasons.append(
            "The proposed payment direction conflicts with your stated intent."
        )

    # Rule 2: Does the amount match what the user expects?
    if expected_amount is not None and actual_amount is not None:
        try:
            expected = float(expected_amount)
            actual = float(actual_amount)

            if expected < 0 or actual < 0:
                raise ValueError

            amount_matches = abs(expected - actual) < 0.01

            checks.append({
                "check": "expected_amount",
                "passed": amount_matches,
            })

            if not amount_matches:
                score += 15
                reasons.append(
                    "The proposed amount differs from the amount you expected."
                )
        except (ValueError, TypeError):
            errors.append("Amounts must be valid non-negative numbers.")

    # Rule 3: Is the recipient the one the user expected?
    if expected_recipient and actual_recipient:
        recipient_matches = (
            str(expected_recipient).strip().casefold()
            == str(actual_recipient).strip().casefold()
        )

        checks.append({
            "check": "expected_recipient",
            "passed": recipient_matches,
        })

        if not recipient_matches:
            score += 25
            reasons.append(
                "The proposed recipient differs from the recipient you expected."
            )

    # Rule 4: Does the communication claim align with the stated goal?
    claim_to_goal = {
        "refund_ready": "receive_refund",
        "money_sent_to_you": "receive_money",
        "merchant_payment": "pay_merchant",
        "friend_transfer": "send_money",
    }

    if claim in claim_to_goal:
        claim_matches = claim_to_goal[claim] == goal

        checks.append({
            "check": "communication_claim",
            "passed": claim_matches,
        })

        if not claim_matches:
            score += 15
            reasons.append(
                "The communication claim does not align with your stated goal."
            )

    score = min(score, 100)

    if score >= 60:
        risk_level = "HIGH"
        status = "INTENT_MISMATCH"
        recommended_action = (
            "Pause. Verify the payment direction and recipient "
            "independently before proceeding."
        )
    elif score >= 25:
        risk_level = "MEDIUM"
        status = "VERIFY_REQUIRED"
        recommended_action = (
            "Check the payment details and confirm that they match "
            "what you intended."
        )
    else:
        risk_level = "LOW"
        status = "NO_MAJOR_MISMATCH_FOUND"
        recommended_action = (
            "No major mismatch was detected by these checks. "
            "This does not guarantee that the transaction is safe."
        )

    if not reasons:
        reasons.append(
            "No mismatch was found among the fields checked. "
            "Other scam indicators may still exist."
        )

    return {
        "status": status,
        "risk_level": risk_level,
        "risk_score": score,
        "intent_match": score == 0,
        "reasons": reasons,
        "checks": checks,
        "recommended_action": recommended_action,
        "disclaimer": (
            "This is a rule-based prototype using supplied scenario data. "
            "It does not independently verify the caller, message, recipient "
            "or real payment."
        ),
    }
