

import re

from datetime import datetime



import altair as alt

import pandas as pd

import requests

import streamlit as st



st.set_page_config(

    page_title="UPI Fraud Shield",

    page_icon="🛡️",

    layout="wide",

    initial_sidebar_state="expanded",

)



DEFAULT_API_URL = "https://upi-fraud-shield-3ip6.onrender.com/api/v1/screen-transaction"



st.markdown("""

<style>

@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');

:root { --ink:#eaf0f8; --muted:#9baac0; --panel:#121d2d; --line:#27364a; --teal:#61e0c1; }

.stApp { background:radial-gradient(ellipse at 85% 0%,#17344a 0%,transparent 34%),#09111e; color:var(--ink); font-family:'DM Sans',sans-serif; }

[data-testid="stHeader"] { background:transparent; }

.block-container { max-width:1420px; padding-top:1.7rem; padding-bottom:3rem; }

h1,h2,h3 { font-family:'Manrope',sans-serif !important; letter-spacing:-.45px; }

.brand-row { display:flex; align-items:center; gap:14px; margin-bottom:22px; }

.brand-mark { width:52px;height:52px;border-radius:17px;display:flex;align-items:center;justify-content:center;background:linear-gradient(145deg,#164b53,#17324a);border:1px solid #2d6b70;font-size:26px; }

.brand-title { font-family:'Manrope',sans-serif;font-size:27px;font-weight:800;line-height:1.15;color:#f0f6ff; }

.brand-sub { color:#9baac0;font-size:13px;margin-top:4px; }

.hero { border:1px solid #2a4156;border-radius:22px;padding:28px;background:linear-gradient(115deg,rgba(20,55,70,.95),rgba(17,28,46,.95));margin-bottom:20px; }

.eyebrow { color:#75e6cd;text-transform:uppercase;letter-spacing:1.8px;font-size:11px;font-weight:800; }

.hero-title { font-family:'Manrope',sans-serif;font-size:clamp(27px,3vw,39px);font-weight:800;line-height:1.16;margin:9px 0 10px;color:#f3f7ff; }

.hero-copy { color:#bdcadb;font-size:15px;max-width:760px;line-height:1.65; }

.surface { border:1px solid var(--line);border-radius:17px;padding:20px;background:rgba(18,29,45,.88);margin-bottom:14px; }

.feature-card { border:1px solid #2a3b50;border-radius:16px;padding:19px;background:linear-gradient(145deg,#152438,#101a2a);min-height:160px; }

.feature-icon { font-size:25px;margin-bottom:10px; }

.feature-title { font-family:'Manrope',sans-serif;font-weight:800;font-size:17px;margin-bottom:6px;color:#edf4ff; }

.feature-copy { font-size:13px;line-height:1.5;color:#9eafc4; }

.small-label { font-size:11px;text-transform:uppercase;letter-spacing:1.2px;font-weight:800;color:#9baac0; }

.result-box { border:1px solid #34506a;border-radius:16px;padding:19px;background:#111e2f;margin:12px 0; }

.result-heading { font-family:'Manrope',sans-serif;font-size:23px;font-weight:800;margin:5px 0 8px; }

.muted { color:#9baac0;font-size:13px;line-height:1.55; }

div.stButton>button,div.stFormSubmitButton>button { border:1px solid #2b9d9a;border-radius:11px;background:linear-gradient(100deg,#146c76,#167c91);color:white;font-weight:700;min-height:43px; }

div.stButton>button:hover,div.stFormSubmitButton>button:hover { border-color:#83f2dc;color:white;filter:brightness(1.08); }

div[data-testid="stMetric"] { border:1px solid #27364a;border-radius:13px;padding:14px;background:#121d2d; }

.stTextInput input,.stTextArea textarea,.stNumberInput input { background:#0d1726; }

[data-testid="stSidebar"] { background:#0c1625;border-right:1px solid #223249; }

.stAlert { border-radius:12px; }

footer {visibility:hidden;}

</style>

""", unsafe_allow_html=True)



# Session state

if "history" not in st.session_state:

    st.session_state.history = []

if "last_payment_result" not in st.session_state:

    st.session_state.last_payment_result = None

if "message_result" not in st.session_state:

    st.session_state.message_result = None





def nav_to(page_name: str):

    st.session_state.navigation = page_name





def mask_vpa(vpa: str) -> str:

    if not isinstance(vpa, str) or "@" not in vpa:

        return "Hidden"

    local, domain = vpa.split("@", 1)

    return f"{local[:2]}***@{domain}"





def record_event(kind: str, label: str, level: str, detail: str):

    st.session_state.history.append({

        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),

        "check_type": kind,

        "scenario": label,

        "result": level,

        "details": detail[:220],

    })





def risk_color(status: str) -> str:

    status = status.upper()

    if any(x in status for x in ["HIGH", "SUSPICIOUS", "SCAM"]):

        return "#ff7b86"

    if any(x in status for x in ["MEDIUM", "CAUTION", "REVIEW"]):

        return "#ffd166"

    if "LOW" in status:

        return "#61e0c1"

    return "#8fb9ff"






def show_risk_result(title: str, level: str, explanation: str, action: str, color=None):
    color = color or risk_color(level)

    html = (
        '<div class="result-box">'
        '<div class="small-label">Safety assessment</div>'
        f'<div class="result-heading" style="color:{color}">{title}</div>'
        f'<div style="color:#dce7f5;line-height:1.6">{explanation}</div>'
        '<hr style="border-color:#2b3c51;margin:15px 0"/>'
        '<div class="small-label">Recommended next step</div>'
        f'<div style="margin-top:6px;color:#eaf0f8;line-height:1.6">{action}</div>'
        '</div>'
    )

    st.markdown(html, unsafe_allow_html=True)






def analyze_message(message: str) -> dict:

    """Transparent demo rules, not an ML model or definitive fraud verdict."""

    rules = [

        (r"\b(pin|otp|one[- ]time password|passcode)\b",

         "Asks about a PIN, OTP or passcode"),

        (r"\b(pay|payment|send|transfer)\b.{0,45}\b(receive|refund|prize|cashback|verify)\b|\b(receive|refund|prize|cashback)\b.{0,45}\b(pin|pay|payment|transfer)\b",

         "Links payment to receiving money, a refund or a reward"),

        (r"\b(urgent|immediately|within \d+ minutes|account blocked|suspended|last warning)\b",

         "Uses urgency or a threat to pressure you"),

        (r"\b(screen share|anydesk|teamviewer|remote access)\b",

         "Requests screen sharing or remote access"),

        (r"\b(click here|bit\.ly|tinyurl\.com|verify now|claim now)\b",
         
         "Contains a link or call to action that needs verification"),


        (r"\b(collect request|approve request|request money)\b",

         "Mentions a collect/payment request"),

    ]

    findings = [

        label for pattern, label in rules

        if re.search(pattern, message, flags=re.I)

    ]



    if not message.strip():

        return {

            "level": "NOT CHECKED",

            "findings": [],

            "advice": "Enter a message to check its wording.",

        }



    if len(findings) >= 2:

        level = "SUSPICIOUS SIGNALS"

        advice = (

            "Do not follow the instructions yet. Verify independently "

            "through the official app or a trusted official contact. "

            "Never share your PIN or OTP."

        )

    elif findings:

        level = "CAUTION — VERIFY"

        advice = (

            "This message contains a warning sign, but text alone cannot "

            "confirm fraud. Do not click links or share secrets; verify "

            "through an official channel."

        )

    else:

        level = "NO RULES TRIGGERED"

        advice = (

            "The demo rules did not find these known warning phrases. "

            "This does not prove the message is safe; verify the sender "

            "and request independently."

        )



    return {"level": level, "findings": findings, "advice": advice}





# Sidebar navigation

with st.sidebar:

    st.markdown(

        "<div class='brand-row'><div class='brand-mark'>🛡️</div>"

        "<div><div style='font-weight:800;font-size:19px'>Fraud Shield</div>"

        "<div class='brand-sub'>UPI safety companion</div></div></div>",

        unsafe_allow_html=True,

    )



    page = st.radio(

        "NAVIGATION",

        [

    "Home",

    "Before I Pay",

    "Verify Payment Intent",

    "Incoming Money",

    "OTP & PIN Safety",

    "Check a Message",

    "My Activity",

    "Model Analytics",

        ],

        label_visibility="collapsed",

        key="navigation",

    )

    st.divider()

    api_url = st.text_input(

        "Transaction API",

        value=DEFAULT_API_URL,

        help="Existing FastAPI endpoint; only used for transaction screening.",

    )

    timeout = st.slider("Backend timeout (seconds)", 5, 45, 15)

    st.caption("Demo prototype · No real payment is initiated or blocked.")



st.markdown(

    "<div class='brand-row'><div class='brand-mark'>🛡️</div>"

    "<div><div class='brand-title'>UPI Fraud Shield</div>"

    "<div class='brand-sub'>Your personal payment safety companion</div></div></div>",

    unsafe_allow_html=True,

)



# VERIFY PAYMENT INTENT

if page == "Verify Payment Intent":

    st.markdown("## 🛡️ Verify Payment Intent")

    st.write(

        "Check whether a proposed payment matches your intention "

        "and the claims made in a call or message."

    )



    with st.form("intent_verification_form"):

        goal = st.selectbox(

            "What are you trying to do?",

            [

                "Receive a refund",

                "Receive money",

                "Pay a merchant",

                "Send money",

                "Verify a payment request",

            ],

        )



        expected_direction = st.selectbox(

            "Expected money direction",

            ["Incoming", "Outgoing"],

        )



        expected_amount = st.number_input(

            "Expected amount (₹)",

            min_value=0.0,

            value=2000.0,

            step=100.0,

        )



        expected_recipient = st.text_input(

            "Expected recipient (optional)",

            placeholder="e.g. Merchant A",

        )



        channel = st.selectbox(

            "Where did the claim come from?",

            ["SMS", "Call", "Other"],

        )



        claim = st.selectbox(

            "What did they claim?",

            [

                "Refund ready",

                "Money sent to you",

                "Merchant payment",

                "Friend transfer",

                "Other / unclear",

            ],

        )



        actual_direction = st.selectbox(

            "What would the proposed payment do?",

            ["Outgoing", "Incoming"],

        )



        actual_amount = st.number_input(

            "Proposed payment amount (₹)",

            min_value=0.0,

            value=2000.0,

            step=100.0,

        )



        actual_recipient = st.text_input(

            "Proposed recipient (optional)",

            placeholder="e.g. Merchant A",

        )



        submitted = st.form_submit_button(

            "🔍 Verify Payment Intent",

            use_container_width=True,

        )



    if submitted:

        goal_map = {

            "Receive a refund": "receive_refund",

            "Receive money": "receive_money",

            "Pay a merchant": "pay_merchant",

            "Send money": "send_money",

            "Verify a payment request": "verify_request",

        }



        claim_map = {

            "Refund ready": "refund_ready",

            "Money sent to you": "money_sent_to_you",

            "Merchant payment": "merchant_payment",

            "Friend transfer": "friend_transfer",

            "Other / unclear": None,

        }



        payload = {

            "user_intent": {

                "goal": goal_map[goal],

                "expected_direction": expected_direction.lower(),

                "expected_amount": expected_amount,

                "expected_recipient": expected_recipient.strip() or None,

            },

            "communication": {

                "channel": channel.lower(),

                "claim": claim_map[claim],

            },

            "payment": {

                "direction": actual_direction.lower(),

                "amount": actual_amount,

                "recipient": actual_recipient.strip() or None,

            },

        }



        try:

            response = requests.post(

                api_url.rsplit("/", 1)[0] + "/verify-intent",

                json=payload,

                timeout=timeout,

            )

            response.raise_for_status()

            result = response.json()



            st.markdown("### Verification result")



            if result["risk_level"] == "HIGH":

                st.error("🚨 HIGH RISK — INTENT MISMATCH")

            elif result["risk_level"] == "MEDIUM":

                st.warning("⚠️ VERIFY PAYMENT DETAILS")

            elif result["risk_level"] == "LOW":

                st.success("No major mismatch found in the checked fields")

            else:

                st.info("Unable to determine risk")



            st.metric("Prototype risk score", f'{result["risk_score"]}/100')

            st.write("**Status:**", result["status"])



            st.markdown("#### Why was this result generated?")

            for reason in result.get("reasons", []):

                st.write(f"- {reason}")



            st.markdown("#### Recommended action")

            st.info(result["recommended_action"])



            st.caption(result.get("disclaimer", ""))



        except requests.RequestException as exc:

            st.error(f"Could not reach the verification API: {exc}")



# HOME

if page == "Home":



    
    st.markdown(
        """
        <div class="hero">
            <div class="eyebrow">PAUSE · CHECK · PROCEED SAFELY</div>
            <div class="hero-title">A safer decision starts<br/>before you tap.</div>
            <div class="hero-copy">
                Check a payment, understand a money request,
                spot OTP/PIN pressure, or review a suspicious message —
                all in one guided experience.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )




    a, b, c, d = st.columns(4, gap="medium")

    cards = [

        (a, "💸", "Before I Pay", "Screen transaction signals before paying."),

        (b, "📥", "Incoming Money", "Understand payments versus collect requests."),

        (c, "🔐", "OTP & PIN Safety", "Check unsafe instructions."),

        (d, "💬", "Check a Message", "Check wording with transparent demo rules."),

    ]



    for col, icon, title, copy in cards:

        with col:

            st.markdown(

                f"<div class='feature-card'><div class='feature-icon'>{icon}</div>"

                f"<div class='feature-title'>{title}</div>"

                f"<div class='feature-copy'>{copy}</div></div>",

                unsafe_allow_html=True,

            )

            st.button(

                f"Open {title}",

                key=f"home_{title}",

                use_container_width=True,

                on_click=nav_to,

                args=(title,),

            )



    st.markdown("### Your recent safety checks")

    if st.session_state.history:

        recent = pd.DataFrame(st.session_state.history[-4:][::-1])

        st.dataframe(recent, use_container_width=True, hide_index=True)

    else:

        st.markdown(

            "<div class='surface'><div class='small-label'>Nothing checked yet</div>"

            "<h3>Start with a situation</h3><div class='muted'>Choose a tool above "

            "or use the sidebar. Results appear here during this session.</div></div>",

            unsafe_allow_html=True,

        )



    st.caption(

        "Educational prototype. It does not connect to Google Pay, PhonePe, "

        "Paytm or bank systems."

    )



# BEFORE I PAY

elif page == "Before I Pay":

    
    st.markdown(
        (
            '<div class="hero">'
            '<div class="eyebrow">Payment safety · Transaction screening</div>'
            '<div class="hero-title">Check before you pay.</div>'
            '<div class="hero-copy">'
            'Use the existing backend to assess the transaction attributes you provide. '
            'This is a screening aid, not a guarantee of safety.'
            '</div></div>'
        ),
        unsafe_allow_html=True,
    )




    mode = st.radio(

        "Choose your experience",

        ["Guided scenario", "Enter custom details"],

        horizontal=True,

    )



    if mode == "Guided scenario":

        scenario = st.selectbox(

            "Choose a demo situation",

            [

                "New recipient with unusually high amount",

                "Frequent transfers in a short time",

                "Several failed PIN attempts",

                "Lower-signal example",

            ],

        )

        presets = {

            "New recipient with unusually high amount":

                ("demo_sender@bank", "new_receiver@bank", 48000.0, 1, 2, 0),

            "Frequent transfers in a short time":

                ("demo_sender@bank", "recipient@bank", 6500.0, 120, 12, 0),

            "Several failed PIN attempts":

                ("demo_sender@bank", "recipient@bank", 3500.0, 180, 1, 3),

            "Lower-signal example":

                ("demo_sender@bank", "known_contact@bank", 450.0, 900, 1, 0),

        }

        sender, receiver, amount, age, count, failed = presets[scenario]

        st.info(

            "Demo data is illustrative. Output depends on the model files "

            "and training data in your project."

        )

    else:

        scenario = "Custom transaction"

        sender, receiver, amount, age, count, failed = "", "", 1000.0, 180, 1, 0



    with st.form("payment_screen_form"):

        st.subheader("Transaction details")

        col1, col2 = st.columns(2)



        with col1:

            vpa_sender = st.text_input(

                "Sender VPA", value=sender, placeholder="sender@bank"

            )

            amount_value = st.number_input(

                "Amount (₹)", min_value=1.0, value=float(amount), step=100.0

            )

            tx_count = st.number_input(

                "Transfers in last 5 minutes",

                min_value=0, value=int(count), step=1,

            )



        with col2:

            vpa_receiver = st.text_input(

                "Receiver VPA", value=receiver, placeholder="receiver@bank"

            )

            account_age = st.number_input(

                "Receiver account age (days)",

                min_value=0, value=int(age), step=1,

            )

            failed_pin = st.number_input(

                "Failed PIN attempts (count only)",

                min_value=0, value=int(failed), step=1,

            )



        st.caption("Never enter an actual UPI PIN, OTP, password, or bank login.")

        submitted = st.form_submit_button(

            "Analyze transaction signals", use_container_width=True

        )



    if submitted:

        if (

            not vpa_sender.strip()

            or not vpa_receiver.strip()

            or "@" not in vpa_sender

            or "@" not in vpa_receiver

        ):

            st.warning(

                "Enter both VPAs in a format such as name@bank. "

                "Use synthetic details for demos."

            )

        else:

            payload = {

                "vpa_sender": vpa_sender.strip(),

                "vpa_receiver": vpa_receiver.strip(),

                "amount": float(amount_value),

                "account_age_days": int(account_age),

                "tx_count_last_5min": int(tx_count),

                "failed_pin_attempts": int(failed_pin),

            }



            try:

                with st.spinner("Analyzing transaction signals..."):

                    response = requests.post(

                        api_url, json=payload, timeout=timeout

                    )



                if not response.ok:

                    st.error(

                        f"Backend returned HTTP {response.status_code}. "

                        "Check the API logs."

                    )

                    st.code(response.text[:1200])

                else:

                    data = response.json()

                    required = [

                        "risk_score", "risk_status",

                        "recommended_action", "anomaly_detected",

                    ]

                    missing = [key for key in required if key not in data]



                    if missing:

                        st.error("API response is missing: " + ", ".join(missing))

                    else:

                        score = float(data["risk_score"])

                        if not 0 <= score <= 100:

                            st.error(

                                "The API risk_score was outside the expected 0–100 range."

                            )

                        else:

                            status = str(data["risk_status"])

                            st.session_state.last_payment_result = data

                            record_event(

                                "Transaction", scenario, status,

                                f"Risk score {score:.1f}/100; "

                                f"anomaly={data['anomaly_detected']}",

                            )



                            m1, m2, m3 = st.columns(3)

                            m1.metric("Backend risk score", f"{score:.1f}/100")

                            m2.metric(

                                "Anomaly flag",

                                "Detected" if data["anomaly_detected"] else "Not detected",

                            )

                            m3.metric(

                                "Backend classification", status.replace("_", " ")

                            )



                            st.progress(

                                int(score),

                                text="Model-reported score (not necessarily a probability)",

                            )



                            show_risk_result(

                                status.replace("_", " "),

                                status,

                                "The backend returned this classification from the "

                                "transaction attributes provided. It is not a "

                                "confirmed finding of fraud.",

                                str(data["recommended_action"]),

                            )



                            explanations = data.get("explainable_ai", [])

                            if isinstance(explanations, list) and explanations:

                                df = pd.DataFrame(explanations)

                                if {"factor", "risk_impact"}.issubset(df.columns):

                                    df["risk_impact"] = pd.to_numeric(

                                        df["risk_impact"], errors="coerce"

                                    )

                                    df = df.dropna(subset=["risk_impact"])



                                    if not df.empty:

                                        st.subheader(

                                            "Why did the model flag these signals?"

                                        )

                                        chart = alt.Chart(df).mark_bar(

                                            cornerRadiusEnd=4

                                        ).encode(

                                            x=alt.X(

                                                "risk_impact:Q",

                                                title="Attribution value returned by backend",

                                            ),

                                            y=alt.Y(

                                                "factor:N", sort="-x", title=None

                                            ),

                                            color=alt.condition(

                                                alt.datum.risk_impact > 0,

                                                alt.value("#ff7b86"),

                                                alt.value("#61e0c1"),

                                            ),

                                            tooltip=["factor", "risk_impact"],

                                        ).properties(height=max(170, 36 * len(df)))

                                        st.altair_chart(

                                            chart, use_container_width=True

                                        )

                            else:

                                st.info(

                                    "No feature-attribution data was returned by the backend."

                                )



                            with st.expander("Privacy response returned by backend"):

                                st.json(data.get(

                                    "privacy_protected",

                                    {"message": "No privacy metadata returned."},

                                ))



                            st.caption(

                                "The backend returns a recommendation only. This "

                                "prototype does not initiate, approve, stop, or "

                                "reverse any payment."

                            )



            except requests.exceptions.Timeout:

                st.error("The backend timed out. Confirm the API is running.")

            except requests.exceptions.ConnectionError:

                st.error(

                    "Cannot connect to the backend. Start FastAPI on port 8000 "

                    "and verify the URL in the sidebar."

                )

            except (requests.exceptions.RequestException, ValueError) as exc:

                st.error(f"Could not complete screening: {exc}")



# INCOMING MONEY

elif page == "Incoming Money":

    
    st.markdown(
        (
            '<div class="hero">'
            '<div class="eyebrow">Payment request awareness</div>'
            '<div class="hero-title">Receiving money should not feel risky.</div>'
            '<div class="hero-copy">'
            'Understand what an incoming payment or collect request means before taking action.'
            '</div></div>'
        ),
        unsafe_allow_html=True,
    )




    st.markdown("### Choose the situation")

    scenario = st.radio(

        "What happened?",

        [

            "Someone says they sent me money",

            "I received a collect/payment request",

            "Someone sent a payment screenshot",

            "Someone says I must pay a fee to receive a refund",

        ],

    )



    details = {

        "Someone says they sent me money": (

            "Verify the credit in your official UPI app or bank statement. "

            "A screenshot or message alone is not proof that money arrived.",

            "Check your actual balance and transaction history. Do not refund "

            "an alleged mistaken payment until you verify it independently.",

            "CAUTION — VERIFY",

        ),

        "I received a collect/payment request": (

            "A collect request asks you to authorize a payment. It is not "

            "the same as receiving money.",

            "Read the request carefully. Decline it if you do not recognize "

            "the person or do not intend to pay.",

            "CAUTION — CHECK REQUEST",

        ),

        "Someone sent a payment screenshot": (

            "Screenshots can be incomplete, edited or unrelated to your account.",

            "Verify the transaction in your own official app or bank statement. "

            "Do not hand over goods based only on a screenshot.",

            "VERIFY INDEPENDENTLY",

        ),

        "Someone says I must pay a fee to receive a refund": (

            "An unexpected demand for an upfront fee can be a scam warning sign.",

            "Do not pay simply because someone pressures you. Contact the "

            "merchant or service through an independently verified official channel.",

            "SUSPICIOUS REQUEST",

        ),

    }



    explanation, action, level = details[scenario]

    show_risk_result(level, level, explanation, action)



    st.caption(

        "This is scenario-based safety guidance, not a live bank transaction check."

    )



    if st.button("Record this safety check", use_container_width=True):

        record_event("Incoming money", scenario, level, action)

        st.success("Safety check added to this session's activity.")



# OTP & PIN SAFETY

elif page == "OTP & PIN Safety":

    
    st.markdown(
        (
            '<div class="hero">'
            '<div class="eyebrow">Protect your credentials</div>'
            '<div class="hero-title">Stop. Think. Never share secrets.</div>'
            '<div class="hero-copy">'
            'Choose what someone is asking you to do. '
            'Fraud Shield explains the risk without asking you to enter any secret.'
            '</div></div>'
        ),
        unsafe_allow_html=True,
    )




    scenario = st.selectbox(

        "What are they asking?",

        [

            "Enter my UPI PIN to receive money",

            "Tell them the OTP I received",

            "Share my screen with supposed bank support",

            "Enter my PIN to approve a payment I recognize",

            "I am unsure why I received an OTP",

        ],

    )



    guidance = {

        "Enter my UPI PIN to receive money": (

            "HIGH RISK — DO NOT PROCEED",

            "A UPI PIN authorizes a payment; it is not needed simply to receive "

            "money. A request to enter it to receive funds is a serious warning sign.",

            "Cancel the request. Open your official UPI app yourself and check "

            "whether you are being asked to pay someone.",

        ),

        "Tell them the OTP I received": (

            "HIGH RISK — KEEP IT PRIVATE",

            "An OTP may authorize a login, transaction or account change. "

            "A caller's claim to be support does not make sharing it safe.",

            "Do not share the code. End the conversation and contact the "

            "organization through a verified official channel.",

        ),

        "Share my screen with supposed bank support": (

            "HIGH RISK — STOP AND VERIFY",

            "Screen sharing can expose messages, account details and verification "

            "codes. Remote-access apps can also give another person control.",

            "Stop screen sharing, disconnect remote access if active, and contact "

            "your bank through its official channel if sensitive information was exposed.",

        ),

        "Enter my PIN to approve a payment I recognize": (

            "PAUSE AND CHECK",

            "Entering a UPI PIN can authorize a payment. Check the recipient "

            "and amount displayed by your official payment app before authorizing.",

            "Proceed only if you initiated the payment and the details are correct. "

            "Never enter your PIN on a website or share it with another person.",

        ),

        "I am unsure why I received an OTP": (

            "DO NOT SHARE THE CODE",

            "An unexpected OTP could indicate someone is attempting an action "

            "using your phone number or account details.",

            "Do not share or forward the OTP. Do not approve an unexpected request. "

            "Check your account through the official app and report suspicious activity.",

        ),

    }



    level, explanation, action = guidance[scenario]

    show_risk_result(level, level, explanation, action)



    st.warning(

        "Never type your actual OTP, UPI PIN, password, or recovery code into this prototype."

    )



    if st.button("Record this safety check", use_container_width=True):

        record_event("OTP/PIN safety", scenario, level, action)

        st.success("Safety check added to this session's activity.")



# CHECK A MESSAGE

elif page == "Check a Message":

   
    st.markdown(
        (
            '<div class="hero">'
            '<div class="eyebrow">Message safety · Demo analysis</div>'
            '<div class="hero-title">Something feels suspicious?</div>'
            '<div class="hero-copy">'
            'Review the wording for common warning signs. '
            'The checker uses transparent rules, not a trained message-classification model.'
            '</div></div>'
        ),
        unsafe_allow_html=True,
    )




    examples = {

        "Choose a sample (optional)": "",

        "OTP request": (

            "Your account will be blocked. Share your OTP with our support "

            "agent immediately to keep your account active."

        ),

        "Fake reward": (

            "Congratulations! You won cashback. Pay a small fee and enter "

            "your PIN to receive the reward."

        ),

        "Unexpected payment request": (

            "Please approve this collect request immediately to receive your refund."

        ),

        "Ordinary message": (

            "Hi, please call me when you are available. Thank you."

        ),

    }



    sample = st.selectbox("Try a sample message", list(examples.keys()))

    message = st.text_area(

        "Message to review",

        value=examples[sample],

        height=150,

        placeholder="Paste message text here. Remove personal information first.",

        help="Do not paste OTPs, PINs, passwords, bank account numbers or other secrets.",

    )



    if st.button("Check message", use_container_width=True):

        if not message.strip():

            st.warning("Enter a message or select a sample.")

        elif len(message) > 10000:

            st.warning("Please keep the message under 10,000 characters.")

        else:

            result = analyze_message(message)

            st.session_state.message_result = result



            show_risk_result(

                result["level"],

                result["level"],

                (

                    "Detected warning signs: "

                    + (

                        "; ".join(result["findings"])

                        if result["findings"]

                        else "No configured warning phrases were detected."

                    )

                ),

                result["advice"],

            )



            st.caption(

                "A rule match is not proof of fraud. No match is not proof of safety. "

                "The text is analyzed locally by this demo function and is not sent "

                "to an external AI service."

            )



            if st.button("Record message check", key="record_message"):

                record_event(

                    "Message check",

                    "User-submitted message",

                    result["level"],

                    "; ".join(result["findings"]) or "No rules triggered",

                )

                st.success("Message check recorded in this session.")



# MY ACTIVITY

elif page == "My Activity":

   
    st.markdown(
        (
            '<div class="hero">'
            '<div class="eyebrow">Your session</div>'
            '<div class="hero-title">Safety activity</div>'
            '<div class="hero-copy">'
            'Review the checks you explicitly recorded during this session. '
            'This history is not a bank statement.'
            '</div></div>'
        ),
        unsafe_allow_html=True,
    )




    history = st.session_state.history



    if history:

        df = pd.DataFrame(history[::-1])

        st.metric("Recorded checks", len(df))

        st.dataframe(df, use_container_width=True, hide_index=True)



        st.download_button(

            "Download session history CSV",

            data=df.to_csv(index=False).encode("utf-8"),

            file_name="fraud_shield_activity.csv",

            mime="text/csv",

            use_container_width=True,

        )



        if st.button("Clear activity history"):

            st.session_state.history = []

            st.rerun()

    else:

        st.info(

            "No checks recorded yet. Use a safety tool and choose "

            "'Record this safety check' to add an entry."

        )



    st.caption(

        "History exists only in the current Streamlit session. CSV exports "

        "contain the recorded scenario names and assessment details."

    )



# MODEL ANALYTICS

elif page == "Model Analytics":

    
    st.markdown(
        (
            '<div class="hero">'
            '<div class="eyebrow">Technical view</div>'
            '<div class="hero-title">Screening analytics</div>'
            '<div class="hero-copy">'
            'Explore the results produced by the existing transaction endpoint. '
            'These are session-level results, not bank-wide statistics.'
            '</div></div>'
        ),
        unsafe_allow_html=True,
    )




    tx_history = [

        item for item in st.session_state.history

        if item["check_type"] == "Transaction"

    ]



    if tx_history:

        df = pd.DataFrame(tx_history)

        st.metric("Recorded transaction screenings", len(df))



        chart = alt.Chart(df).mark_bar(

            cornerRadiusTopLeft=5,

            cornerRadiusTopRight=5,

            color="#61e0c1",

        ).encode(

            x=alt.X("scenario:N", title="Scenario", sort=None),

            y=alt.Y("count():Q", title="Recorded checks"),

            tooltip=["scenario:N", "count():Q"],

        ).properties(height=260)



        st.altair_chart(chart, use_container_width=True)

        st.dataframe(df, use_container_width=True, hide_index=True)

    else:

        st.info(

            "Run a transaction screening and record its result to see "

            "session analytics."

        )



    if st.session_state.last_payment_result is not None:

        with st.expander("Last transaction API response"):

            st.json(st.session_state.last_payment_result)



    st.caption(

        "This page does not establish model accuracy, live fraud rates, "

        "or confirmed fraud outcomes. Those require verified evaluation data."

    )


