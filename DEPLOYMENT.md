# DOT Backend Deployment Instructions

## Prerequisites
- **Python 3.9+**
- **PostgreSQL 13+** with **PostGIS** extension enabled.
- **Google Maps API Key** (Valid and enabled).

## Local Development
1. **Navigate to backend directory**:
   ```bash
   cd backend
   ```
2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
3. **Configure Environment**:
   - Rename `.env.example` to `.env` (already created).
   - Ensure `DATABASE_URL` points to your running PostgreSQL instance.
   - Example: `DATABASE_URL=postgresql://postgres:password@localhost:5432/dot_db`
4. **Initialize Database**:
   - Ensure PostgreSQL service is running.
   - Create the database and enable PostGIS:
     ```bash
     # You can use the provided script if you have credentials configured
     python create_db_script.py
     ```
   - Run Migrations:
     ```bash
     alembic upgrade head
     ```
5. **Run Server**:
   ```bash
   uvicorn app.main:app --reload
   ```
   - Documentation available at: `http://localhost:8000/docs`

## Production Deployment (Render/cloud)
1. **Docker**:
   - A `Dockerfile` is provided (create one if missing).
   - Build image: `docker build -t dot-backend .`
   - Run: `docker run -p 8000:8000 --env-file .env dot-backend`
2. **Environment Variables**:
   - Set all variables from `.env` in your cloud provider's dashboard.
3. **Database**:
   - Use a managed PostgreSQL service (e.g., Render PostgreSQL, AWS RDS).
   - **Crucial**: Enable PostGIS extension on the manage DB (`CREATE EXTENSION postgis;`).

## Folder Structure
- `app/models`: Database tables.
- `app/schemas`: API request/response models.
- `app/api/v1`: API routes.
- `app/core`: Configuration and Security (JWT).
