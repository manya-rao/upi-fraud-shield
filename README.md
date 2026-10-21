# 🛡️ UPI Fraud Shield
### AI-Powered UPI Fraud Detection & Digital Payment Safety

UPI Fraud Shield is an AI-assisted fraud-risk screening prototype designed to help users identify suspicious digital payment activity before making payment decisions. It combines machine learning, anomaly detection, explainable AI, and privacy-conscious processing to make digital payments safer and easier to understand.

🌐 **Live Demo:** https://upi-fraud-shield-man.streamlit.app/

---

## 🚨 Problem Statement

The rapid growth of digital payments has increased exposure to fraudulent transactions, phishing messages, impersonation, and social engineering attacks. Many users struggle to recognize suspicious payment requests before sending money.

UPI Fraud Shield aims to address this challenge by providing understandable risk assessments, identifying suspicious transaction patterns, and offering safety recommendations before users act.

## 💡 Our Solution

UPI Fraud Shield provides an interactive dashboard that helps users evaluate potential fraud risks through transaction screening, payment-intent verification, message analysis, and digital-payment safety guidance.

The system provides risk scores, risk classifications, explainable indicators, and recommended precautions to support informed decisions.

## ✨ Key Features

- **Before I Pay:** Screen transaction details and assess potential fraud risk.
- **Verify Payment Intent:** Help assess whether a payment request appears consistent with the stated intent.
- **Incoming Money Safety:** Provide guidance for evaluating incoming-payment scenarios.
- **OTP & PIN Safety:** Promote safer handling of sensitive authentication information.
- **Check a Message:** Help users assess suspicious messages and potential phishing indicators.
- **My Activity:** Review recorded safety-check activity.
- **Model Analytics:** View model-related insights and transaction-risk results.
- **Explainable AI:** Display factors contributing to a transaction-risk assessment.
- **Privacy-Conscious Processing:** Use hashed payment identifiers and privacy-related response fields where applicable.

> **Important:** This is a prototype and decision-support tool. It does not initiate, approve, block, or reverse real payments. Risk assessments are indicative and should not be treated as guarantees.

## 🧠 AI & Machine Learning

The prototype combines transaction feature analysis, anomaly detection, and explainable risk indicators to assess potentially suspicious activity.

Example transaction signals include:

- Transaction amount
- Recipient account age
- Frequency of recent transfers
- Failed PIN-attempt count

The system returns an estimated risk score, a risk classification, contributing factors, and a recommended action.

Model outputs depend on the available model files, features, and training data. They require further validation before any real-world financial use.

## 🏗️ System Architecture

```text
              User
               |
               v
     Streamlit Web Dashboard
               |
               v
        FastAPI Backend
               |
        +------+------+
        |             |
        v             v
  Risk Prediction   Intent Verification
        |
        v
  Anomaly Detection
        |
        v
 Explainable AI & Risk Result
        |
        v
 Privacy-Conscious Response
```

## 🛠️ Technology Stack

| Component | Technology |
|---|---|
| Frontend and dashboard | Streamlit |
| Backend API | FastAPI |
| Programming language | Python |
| Machine learning | Scikit-learn and available trained models |
| Data processing | Pandas, NumPy |
| HTTP communication | Requests |
| API documentation | FastAPI / OpenAPI |
| Version control | Git and GitHub |
| Deployment | Streamlit Community Cloud and Render |
| Authentication and database integration | Supabase (in development) |

## 🚀 Live Demo

Explore the deployed prototype:

**https://upi-fraud-shield-man.streamlit.app/**

The backend API documentation is available at:

**https://upi-fraud-shield-3ip6.onrender.com/docs**

Free-tier backend services may take time to wake up after inactivity.

## 💻 Run Locally

### Prerequisites

- Python 3.11 or a compatible Python version
- Git
- pip

### 1. Clone the repository

```bash
git clone https://github.com/manya-rao/upi-fraud-shield.git
cd upi-fraud-shield
```

### 2. Create and activate a virtual environment

**Windows PowerShell**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If the dashboard and backend have separate dependency files, install the dependencies required by each component.

### 4. Start the backend

Run the FastAPI application using the module and entry point configured in your project. For example, if the FastAPI instance is named `app` in `app.py`:

```bash
uvicorn app:app --reload
```

Run this command from the directory containing that backend module. Adjust the module path if your project uses a different entry point.

### 5. Start the dashboard

Open a second terminal and run:

```bash
streamlit run dashboard/app.py
```

Open the local URL shown in the terminal.

## 🔐 Privacy & Security

UPI Fraud Shield is designed with privacy and security awareness in mind.

- Avoid collecting actual UPI PINs, OTPs, bank passwords, or banking login credentials.
- Use appropriate safeguards when storing or processing payment identifiers.
- Keep API keys and other secrets out of source control.
- Apply authentication, authorization, and database access controls before storing per-user information.
- Treat model predictions as advisory rather than definitive fraud determinations.

## 🔮 Future Enhancements

- Complete and validate secure user authentication.
- Implement persistent, isolated per-user activity history.
- Improve fraud detection using representative and validated datasets.
- Evaluate model precision, recall, false-positive rates, and robustness.
- Enhance phishing detection and suspicious-message analysis.
- Improve dashboard usability and accessibility.
- Conduct controlled user testing and performance evaluation.

## 🎯 Project Stage

**Prototype**

UPI Fraud Shield currently demonstrates a deployed dashboard, backend APIs, transaction-risk analysis, explainable outputs, and digital-payment safety modules. Authentication, persistent user history, model validation, and deployment reliability require further testing and improvement.

## 👥 Contributors

Developed as a FinTech cybersecurity project focused on improving digital-payment awareness and fraud-risk assessment.

Add your team members and their GitHub profiles here.

## ⚠️ Disclaimer

UPI Fraud Shield is an educational and experimental prototype. It is not affiliated with or endorsed by NPCI, any bank, or any UPI payment provider. It is not a substitute for official bank security systems, and its predictions may be inaccurate. Never share real payment credentials or sensitive banking information.

## 📄 License

Choose and add an appropriate open-source license before distributing the project. Until a license is added, standard copyright restrictions apply.
