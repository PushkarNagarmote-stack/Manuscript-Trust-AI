# ManuscriptTrust AI

AI-powered Editorial Version Intelligence Platform — Ingests manuscript versions, detects meaningful changes, tracks intended corrections, recommends best final candidates, and produces downloadable trust reports.

---

## Quick Start (How to Run)

### Option 1: Run Everything with 1 Click (Windows)
Double-click `start-all.bat` in this folder. It will launch both the Backend and Frontend servers automatically in separate terminal windows.

- **Frontend Application**: [http://localhost:3000](http://localhost:3000)
- **Backend API & Swagger Docs**: [http://localhost:8000/docs](http://localhost:8000/docs)

---

### Option 2: Run Manually via Command Line

#### 1. Start the Backend Server
```powershell
cd manuscripttrust-ai\manuscripttrust-ai\backend
.\venv\Scripts\uvicorn.exe app.main:app --reload --port 8000
```

#### 2. Start the Frontend Application
```powershell
cd frontend
npm run dev
```

---

## Backend Test Suite

To run all 44 backend unit, integration, and API tests:
```powershell
cd manuscripttrust-ai\manuscripttrust-ai\backend
.\venv\Scripts\pytest.exe
```
