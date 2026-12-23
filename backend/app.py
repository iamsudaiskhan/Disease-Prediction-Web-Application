import json
import os
import secrets
from pathlib import Path

import joblib
import pandas as pd
from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_jwt_extended import JWTManager, create_access_token, jwt_required
from werkzeug.security import check_password_hash, generate_password_hash

from train_model import MODEL, train

HERE = Path(__file__).parent
ADVICE = {
    "Allergy": "Avoid known allergens and see a specialist if it continues.",
    "Asthma": "Keep your inhaler close and avoid dust and smoke.",
    "Bronchitis": "Rest, drink fluids, and see a doctor if the cough lasts.",
    "Cold": "Rest and drink warm fluids.",
    "Covid-19": "Stay away from others and get tested.",
    "Diabetes": "Ask a doctor for a blood sugar test.",
    "Flu": "Rest, drink fluids, and see a doctor if the fever stays high.",
    "Hypertension": "Have your blood pressure measured.",
    "Migraine": "Rest in a dark, quiet room and avoid triggers.",
    "Pneumonia": "See a doctor as soon as possible.",
}


def create_app(users_file=HERE / "users.json"):
    app = Flask(__name__)
    CORS(app)
    # Without JWT_SECRET_KEY, a new key is made at each start and old logins expire.
    app.config["JWT_SECRET_KEY"] = os.environ.get("JWT_SECRET_KEY") or secrets.token_hex(32)
    JWTManager(app)
    model = joblib.load(MODEL) if MODEL.exists() else train()
    symptoms = list(model.feature_names_in_)
    users_file = Path(users_file)

    def load_users():
        return json.loads(users_file.read_text()) if users_file.exists() else {}

    @app.get("/symptoms")
    def list_symptoms():
        return jsonify(symptoms)

    @app.post("/register")
    def register():
        data = request.get_json(silent=True) or {}
        name, email, password = (data.get(k) for k in ("name", "email", "password"))
        if not (name and email and password):
            return jsonify(error="All fields are required"), 400
        users = load_users()
        if email in users:
            return jsonify(error="Email already exists"), 409
        users[email] = {"name": name, "password": generate_password_hash(password)}
        users_file.write_text(json.dumps(users))
        return jsonify(message="User registered successfully"), 201

    @app.post("/login")
    def login():
        data = request.get_json(silent=True) or {}
        email = data.get("email")
        user = load_users().get(email)
        if not user or not check_password_hash(user["password"], data.get("password") or ""):
            return jsonify(error="Invalid credentials"), 401
        return jsonify(token=create_access_token(identity=email),
                       user={"name": user["name"], "email": email})

    @app.post("/predict")
    @jwt_required()
    def predict():
        answers = (request.get_json(silent=True) or {}).get("symptoms")
        if not isinstance(answers, dict) or set(answers) != set(symptoms) \
                or not all(v in (0, 1) for v in answers.values()):
            return jsonify(error=f"Send 0 or 1 for each of: {', '.join(symptoms)}"), 400
        scores = model.predict_proba(pd.DataFrame([answers])[symptoms])[0]
        top = sorted(zip(model.classes_, scores), key=lambda p: -p[1])[:3]
        return jsonify(prediction=top[0][0], suggestion=ADVICE[top[0][0]],
                       top=[{"disease": d, "probability": round(float(p), 3)} for d, p in top])

    return app


if __name__ == "__main__":
    create_app().run(port=5000)
