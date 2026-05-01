# Analytics Dashboard Standalone

Standalone backend analytics POC using FastAPI.

Contains:
- Specification
- Plan
- Task breakdown
- Implementation guidance

## Prerequisites
- Python 3.10+
- Node.js 18+
- Docker Desktop

## Backend Setup
python -m venv venv  
venv\Scripts\activate  
pip install -r requirements.txt  
docker compose up -d  
uvicorn app.main:app --reload  

## Frontend Setup
npm install  
npm run dev  

## Auth
Demo credentials:
username: admin  
password: admin