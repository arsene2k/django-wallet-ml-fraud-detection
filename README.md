# Digital Wallet & Machine Learning Fraud Detection

A Django-based multi-currency digital wallet integrated with
Random Forest machine learning for suspicious transaction detection.

## Features

- User registration and authentication
- Multi-currency payments (GBP, USD, EUR)
- Money transfers and payment requests
- Automated fraud risk scoring
- Administrator fraud monitoring dashboard
- Fraud alert review and tracking
- Automated integration testing

## Technologies

Python, Django, SQLite, Scikit-learn, Pandas, NumPy,
Joblib, Matplotlib and Bootstrap.

## Machine Learning

The Random Forest classifier was trained on 50,000 synthetic
financial transactions using seven transaction characteristics.

The dataset was split into 30,000 training samples,
10,000 validation samples and 10,000 testing samples.

## Model Performance

| Metric | Result |
|---|---:|
| Accuracy | 97.93% |
| Precision | 83.56% |
| Recall | 73.05% |
| F1-score | 77.96% |
| ROC-AUC | 98.59% |
| Average Precision | 87.46% |
| False Positive Rate | 0.76% |

## Evaluation Charts

![Confusion Matrix](fraud_detection/artifacts/confusion_matrix.png)

![Feature Importance](fraud_detection/artifacts/feature_importance.png)

## Installation

Create and activate a Python virtual environment.

Install dependencies:

    python -m pip install -r requirements.txt

Generate training data:

    python -m fraud_detection.generate_data

Train the model:

    python -m fraud_detection.train_model

Apply database migrations:

    python manage.py migrate

Create an administrator:

    python manage.py createsuperuser

Start the application:

    python manage.py runserver

Open http://127.0.0.1:8000/webapps2025/login/

## Testing

    python manage.py test payapp.tests.FraudDetectionTests -v 2

All five automated integration tests passed during development.

## Limitations

This project uses simulated money, synthetic transaction data
and fixed exchange rates. Model results do not establish
real-world fraud detection performance.

Transactions identified as suspicious are flagged for
administrator review rather than automatically blocked.

This is a portfolio project, not production financial software.

## Author

Arsene Nkwaya

BSc (Hons) Computing for Business and Management
University of Sussex

GitHub: https://github.com/arsene2k
