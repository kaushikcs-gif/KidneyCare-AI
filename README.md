# KidneyCare AI

KidneyCare AI is an academic prototype for CKD risk-assessment workflows and healthcare management. It intentionally does not display clinical predictions until a real dataset has been used to train, evaluate, and connect a model.

## Project structure

- `src/` — React and Tailwind frontend
- `backend/` — FastAPI REST API, MongoDB access, authentication, and assessment routes
- `backend/machine_learning/` — feature ordering, preprocessing, and the model integration point

## Frontend

The Vite frontend is ready to explore with the project’s normal development workflow. It includes the public landing pages, patient workspace, doctor workspace, guided assessment, education, health tracking, reminders, appointments, and educational chatbot.

## Backend setup

1. Create a Python virtual environment inside `backend/`.
2. Install `backend/requirements.txt`.
3. Copy `backend/.env.example` to `backend/.env` and add your MongoDB Atlas URI and a long JWT secret.
4. Start the API with `uvicorn main:app --reload` from the `backend/` folder.

The API exposes `/api/health`, `/api/auth/register`, `/api/auth/login`, and protected assessment routes. Passwords are hashed and access tokens include the user role.

## Connecting a real ML model

Place an evaluated model in `backend/machine_learning/saved_model/ckd_model.joblib`, then implement the dataset-specific preprocessing and prediction logic in `predict.py`. Keep the feature order aligned with the actual training dataset. Add evaluation notes and limitations before presenting results.

This project is for education and demonstration only. It is not a medical diagnostic tool and must not be used to make treatment decisions.
