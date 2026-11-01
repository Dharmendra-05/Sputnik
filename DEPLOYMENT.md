# Sputnik FastAPI Backend Deployment Guide

This guide describes how to deploy the Sputnik Python backend microservice and link it with the **Sputnik — The Companion** web application hosted on Vercel.

---

## 1. Cloud Backend Deployment Options

Because Sputnik runs classical ML inference (Multinomial Logistic Regression, Calibrated Linear SVM) and memory-resident TF-IDF indexing across 20,463 verified passages, the backend is designed to run on a persistent web service or container.

### Option A: Render (Recommended — Free Tier)
1. Fork or push this repository (`Dharmendra-05/Sputnik`) to your GitHub account.
2. Sign in to [Render.com](https://render.com) and click **New +** -> **Web Service**.
3. Connect your repository `Sputnik`.
4. Render will automatically detect `render.yaml` or you can manually configure:
   - **Environment**: Python
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn api:app --host 0.0.0.0 --port $PORT`
5. Click **Create Web Service**. Once deployed, Render provides a public HTTPS URL (e.g. `https://sputnik-backend-api.onrender.com`).

### Option B: Railway.app (1-Click)
1. Sign in to [Railway.app](https://railway.app).
2. Click **New Project** -> **Deploy from GitHub repo** -> select `Sputnik`.
3. Railway automatically detects the `Procfile` and mounts the service with a public domain.

### Option C: Docker / Fly.io / Hugging Face Spaces
Use the included [`Dockerfile`](file:///home/fartin/Projects/Academic%20Projects/Machine%20Learning/Sputnik/Dockerfile):
```bash
docker build -t sputnik-api .
docker run -p 8000:8000 sputnik-api
```

---

## 2. Linking Backend to Vercel (Sputnik — The Companion)

Once your backend is live with a public URL:

1. Open your Vercel Dashboard for **Sputnik-The-Companion**.
2. Go to **Settings** -> **Environment Variables**.
3. Add:
   - **Key**: `VITE_SPUTNIK_API_URL`
   - **Value**: `https://your-sputnik-api.onrender.com` (no trailing slash)
4. Redeploy the frontend.
5. Alternatively, open the running web app, click the **Engine Status** pill (`Local ML · 0 GPU` or `FastAPI Connected`), and paste your URL directly into the **Backend Endpoint URL** field to connect instantly.

---

## 3. Local Development Mode
To connect the local Companion website to this local backend:
```bash
# Terminal 1 (Backend):
./start_api.sh

# Terminal 2 (Website Frontend):
cd ../Sputnik-The-Companion
npm run dev
```
The status pill in the header will turn green: `FastAPI Connected`.

