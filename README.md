# Disease prediction app

[![tests](https://github.com/iamsudaiskhan/Disease-Prediction-Web-Application/actions/workflows/tests.yml/badge.svg)](https://github.com/iamsudaiskhan/Disease-Prediction-Web-Application/actions/workflows/tests.yml)

A React app that asks ten yes/no questions about symptoms and shows the three most likely conditions out of ten. A Flask API runs a scikit-learn model behind a login.

**This is a class project, not medical advice.**

![Result screen](docs/result.png)

## Model

| | |
|---|---|
| Data | 7,000 rows, 700 for each condition, 10 yes/no symptoms |
| Model | Logistic regression |
| Accuracy | **65.8%** in 5-fold cross-validation (guessing gives 10%) |

Many rows in the data are identical, so I keep each symptom pattern in a single fold. The model is always scored on patterns it has not seen.

The most common mistakes are asthma predicted as bronchitis and a cold predicted as an allergy. The symptom rates in the data are very regular, which suggests it was simulated, so the score says nothing about real patients.

## Run it

```bash
# API, on port 5000
cd backend
pip install -r requirements.txt
python train_model.py        # trains the model and prints the scores
python app.py

# Web app, on port 3000, in a second terminal
cd frontend
npm install
npm start
```

Set `JWT_SECRET_KEY` to keep logins valid after a restart. Run the API tests with `pytest` inside `backend`.

## How it fits together

- `GET /symptoms` gives the web app its questions, so they always match what the model was trained on.
- `POST /register` and `POST /login` store hashed passwords and return a token.
- `POST /predict` needs that token and returns the top three conditions with probabilities.

Accounts are kept in a local JSON file, which is fine for a demo but not for real users.

## Built with

Python, Flask, scikit-learn, pandas, React, Bootstrap
