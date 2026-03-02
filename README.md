# 🐳 E-Commerce Microservices — Docker Architecture

A fully containerized microservices application demonstrating modern Docker best practices with three independent services orchestrated via Docker Compose.

---

## 🏗️ Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                     Docker Network: app-network              │
│                                                             │
│  ┌──────────────┐    ┌────────────────┐    ┌────────────┐  │
│  │   Frontend   │───▶│ Student Service │───▶│  Database  │  │
│  │   (Nginx)    │    │  (Flask/Python) │    │(PostgreSQL)│  │
│  │  Port: 8080  │    │   Port: 5000    │    │  Port:5432 │  │
│  └──────────────┘    └────────────────┘    └─────┬──────┘  │
│                                                   │         │
└───────────────────────────────────────────────────┼─────────┘
                                                    │
                                              ┌─────▼──────┐
                                              │   Volume   │
                                              │postgres-data│
                                              └────────────┘
```

### Services

| Service | Image | Port | Description |
|---------|-------|------|-------------|
| `frontend` | Custom Nginx | `8080` | Web UI — serves static HTML, proxies `/api/` to student-service |
| `student-service` | Custom Python/Flask | `5000` (internal) | REST API for CRUD operations on student records |
| `db` | `postgres:16-alpine` | `5432` (internal) | Persistent relational database |

---

## 📁 Project Structure

```
ecommerce-microservices/
├── docker-compose.yml          # Orchestration — all services, networks, volumes
├── .env                        # Environment variables (DB credentials, etc.)
│
├── frontend/
│   ├── Dockerfile              # Nginx container build
│   ├── nginx.conf              # Reverse proxy config + /health endpoint
│   └── index.html              # Single-page web UI
│
├── student-service/
│   ├── Dockerfile              # Python/gunicorn container build
│   ├── app.py                  # Flask REST API with SQLAlchemy ORM
│   └── requirements.txt        # Python dependencies
│
└── db-init/
    └── init.sql                # DB initialization script (mounted as volume)
```

---

## 🚀 Getting Started

### Prerequisites
- Docker Engine ≥ 24.x
- Docker Compose ≥ 2.x

### Run the Application

```bash
# Clone / navigate to project directory
cd ecommerce-microservices

# Build and start all services
docker compose up --build

# Run in detached (background) mode
docker compose up --build -d

# Open in browser
open http://localhost:8080
```

### Stop the Application

```bash
# Stop containers (keep volumes)
docker compose down

# Stop and remove volumes (⚠️ deletes all student data)
docker compose down -v
```

---

## 🔌 API Reference

Base URL: `http://localhost:8080/api` (via Nginx proxy)

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/health` | Service health status |
| `GET` | `/students` | List all students |
| `POST` | `/students` | Create a student |
| `GET` | `/students/{id}` | Get student by DB ID |
| `GET` | `/students/by-student-id/{sid}` | Get student by student ID |
| `PUT` | `/students/{id}` | Update student |
| `DELETE` | `/students/{id}` | Delete student |

#### Example: Create a Student

```bash
curl -X POST http://localhost:8080/api/students \
  -H "Content-Type: application/json" \
  -d '{"name":"Jane Smith","student_id":"S2024001","department":"Computer Science","gpa":3.8}'
```

---

## 🔍 Health Checks

Each service exposes a health check:

```bash
# Frontend (Nginx)
curl http://localhost:8080/health

# Student Service (via proxy)
curl http://localhost:8080/api/health

# Check Docker health status
docker compose ps
```

---

## ⚙️ Configuration

Edit `.env` to change credentials:

```env
POSTGRES_USER=admin
POSTGRES_PASSWORD=securepassword123
POSTGRES_DB=studentsdb
```

> ⚠️ For production, use Docker Secrets or a secrets manager instead of `.env`.

---

## 📊 Resource Limits (per service)

| Service | CPU Limit | Memory Limit | CPU Reserve | Memory Reserve |
|---------|-----------|--------------|-------------|----------------|
| `frontend` | 0.25 cores | 128 MB | 0.05 cores | 32 MB |
| `student-service` | 0.50 cores | 256 MB | 0.10 cores | 64 MB |
| `db` | 0.50 cores | 512 MB | 0.10 cores | 128 MB |

---

## 🛠️ Useful Commands

```bash
# View logs for a specific service
docker compose logs -f student-service

# Rebuild a single service
docker compose build student-service
docker compose up -d --no-deps student-service

# Open a shell in the DB container
docker exec -it ecommerce-db psql -U admin -d studentsdb

# List all students directly in DB
docker exec -it ecommerce-db psql -U admin -d studentsdb -c "SELECT * FROM students;"

# Inspect the persistent volume
docker volume inspect ecommerce-microservices_postgres-data
```

---

## 🔑 Key Docker Concepts Demonstrated

| Concept | Where Used |
|---------|-----------|
| **Custom Docker networks** | `app-network` bridge — services communicate by container name |
| **Named volumes** | `postgres-data` — persists PostgreSQL data across restarts |
| **Environment variables** | `.env` file + Compose `environment:` section |
| **Health checks** | All 3 services; `depends_on: condition: service_healthy` |
| **Resource limits** | `deploy.resources.limits` on all services |
| **Multi-stage dependency** | `frontend` waits for `student-service` which waits for `db` |
| **Reverse proxy** | Nginx forwards `/api/` to Flask service |
| **Non-root user** | Flask container runs as `appuser` |
# Cloudws-5
