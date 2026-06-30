# Cybersecurity Risk Prediction Web Application

This is a full-stack web application that predicts cybersecurity risk exposure among digitally active households in Hargeisa, Somaliland, using a Machine Learning model (Logistic Regression).

## Architecture

The project consists of three main services:
1. **Frontend (Next.js + Tailwind CSS)**: Multi-section form and an analytics dashboard.
2. **Backend (Node.js + Express + Prisma)**: REST API handling data storage, validation (Zod), authentication (JWT), and ML service integration.
3. **ML Service (FastAPI + scikit-learn)**: Python microservice exposing a `/predict` endpoint, built using artifacts from the trained Logistic Regression model.
4. **Database**: PostgreSQL storing users, households, and predictions.

## Setup Instructions

### Prerequisites
- Docker and Docker Compose installed.

### 1. Running with Docker Compose (Recommended)

1. Navigate to the project root directory.
2. Run the following command to spin up the database, ML service, backend, and frontend:
   ```bash
   docker-compose up --build
   ```
3. Once all services are running, the application will be accessible at:
   - **Frontend**: http://localhost:3000
   - **Backend API**: http://localhost:5000
   - **ML Service**: http://localhost:8000

The backend automatically pushes the Prisma schema to the database and runs the seed script to create the initial admin user.

### Admin Credentials
The initial admin user seeded into the database uses:
- **Email**: `admin@cybersecurity-research.com`
- **Password**: `Admin$123!`

### 2. Manual Development Setup

If you prefer to run the services individually for development:

**ML Service:**
```bash
cd ml-service
python -m venv venv
# Activate venv (e.g., .\venv\Scripts\activate on Windows)
pip install -r requirements.txt
# Train the model (generates model artifacts in /models)
python train.py
# Run the FastAPI server
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

**Backend:**
```bash
cd backend
npm install
# Ensure you have a running PostgreSQL database and update .env
npx prisma db push
npm run seed
npm run dev
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

## Dataset & ML Methodology

The predictive model is built using the provided `Group4_Revised_Cybersecurity_Risk_Dataset.csv` (3,502 rows, 23 predictors). 
The pipeline uses:
- **Scaling**: `StandardScaler` on numerical features.
- **Encoding**: `OneHotEncoder` for nominal variables, `OrdinalEncoder` for ordinal variables.
- **Model**: `LogisticRegression(class_weight='balanced')`.
- **Split**: 70% Train, 15% Validation, 15% Test.

**Test Set Evaluation Metrics:**
- **Accuracy**: ~90.87%
- **F1-Score (Weighted)**: 0.9091
- **AUROC**: ~0.9759
