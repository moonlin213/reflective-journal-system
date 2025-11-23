# Student Reflective Journal (SRJ) - 9900-F16B-CAKE

## Project Overview
This is a comprehensive Student Reflective Journal system designed for clinical optometry education. It features a full-stack microservices architecture integrating:
- **Frontend**: React (Vite) with a responsive UI.
- **Backend**: FastAPI (Python) for high-performance RESTful APIs.
- **AI Service**: Dedicated microservice for Speech-to-Text (Whisper) and content generation/summarization (LLMs).
- **Infrastructure**: PostgreSQL (Database) and MinIO (Object Storage) orchestrated via Docker.

## Prerequisites
- **Docker Desktop** (Windows/Mac) or **Docker Engine** (Linux).
- Ensure Docker is running before starting the application.

---

## 🚀 Quick Start (One-Click Run)

We have provided automated scripts to build and run the entire system on any platform.

### Windows
Double-click `run.bat` in the project root directory.

### Linux / macOS
Open a terminal in the project root and run:
```bash
chmod +x run.sh
./run.sh
```

### Manual Method
If you prefer standard Docker commands:
```bash
docker-compose up -d --build
```

---

## 🌐 Accessing the System

Once the containers are running (wait ~1-2 minutes for AI models to load), access the services at:

| Service | URL | Description |
|---------|-----|-------------|
| **Web Application** | [http://localhost](http://localhost) | Main Student/Staff Interface |
| **API Documentation** | [http://localhost:18000/docs](http://localhost:18000/docs) | Swagger UI for Backend Endpoints |
| **MinIO Console** | [http://localhost:9001](http://localhost:9001) | Object Storage GUI (User/Pass: `minioadmin`) |
| **Database Admin** | [http://localhost:18080](http://localhost:18080) | Adminer DB Interface |

---

## 🏛️ Technical Architecture (Technical Quality)

The system demonstrates professional design patterns and technical robustness:

1.  **Microservices Architecture**: 
    - Separated concerns between the core API and resource-intensive AI tasks.
    - Services communicate via RESTful APIs.
2.  **Containerization**: 
    - Fully Dockerized environment ensures consistency across dev and prod.
    - **Nginx Reverse Proxy**: The frontend container uses Nginx to serve static assets and securely proxy API requests (`/api/*`) to the backend, eliminating CORS issues and exposing a single port (80).
3.  **Scalability**:
    - Stateless application servers (API & AI) allow horizontal scaling.
    - Async I/O in FastAPI handles high concurrency.
4.  **Data Integrity**:
    - Relational data stored in PostgreSQL with strict Foreign Key constraints.
    - Unstructured data (audio/images) stored in MinIO (S3-compatible).

## 🧪 Testing & Quality Assurance

We adhere to strict code quality and testing standards:

-   **Backend Testing**: Located in `Back-end/backend/tests`.
    -   Run tests via: `docker exec -it srj-backend pytest`
    -   Includes unit tests for API endpoints and integration tests for complex flows (e.g., Journal Submission -> AI Processing).
-   **Frontend Testing**: Located in `Front-end/src/__tests__`.
-   **Type Safety**: 
    -   Pydantic models for Backend data validation.
    -   Prop-types/JSDoc for Frontend component clarity.

## 🎨 User Interface

The frontend provides a modern, responsive experience:
-   **Role-Based Access**: Distinct views for Students (Journal Entry) and Supervisors (Feedback Dashboard).
-   **Accessibility**: Semantic HTML and clear contrast.
-   **Usability**: 
    -   Real-time form validation.
    -   Interactive feedback loops (AI suggestions).
    -   Mobile-friendly layout for clinical settings.

---

## Troubleshooting

-   **Port Conflicts**: Ensure ports 80, 18000, 5432, 9000/9001 are free.
-   **AI Service Latency**: The first run requires downloading model weights from HuggingFace. This may take time depending on internet speed. Check logs via `docker logs -f srj-ai-service`.
