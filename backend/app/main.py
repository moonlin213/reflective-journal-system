from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text


from . import models
from .database import engine
from .routers import auth, dicts, journals, feedback, followups, analytics, users

def create_db_and_tables():
    print("--- Attempting to create tables... ---")
    table_names = models.Base.metadata.tables.keys()
    print(f"--- Tables found in metadata: {list(table_names)} ---")
    try:
        with engine.connect() as connection:
            connection.execute(text("CREATE EXTENSION IF NOT EXISTS citext"))
            connection.commit()
        models.Base.metadata.create_all(bind=engine)
        print("--- Tables created successfully (or already exist). ---")
    except Exception as e:
        print(f"--- An error occurred during table creation: {e} ---")


app = FastAPI()

@app.on_event("startup")
def on_startup():
    create_db_and_tables()


# CORS middleware
# Adjust origins based on your frontend URL
origins = [
    "http://localhost",
    "http://localhost:3000",
    "http://localhost:5173",
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(users.router, prefix="/users", tags=["users"])
app.include_router(dicts.router, prefix="/dicts", tags=["dicts"])
app.include_router(journals.router, prefix="/journals", tags=["journals"])
app.include_router(feedback.router, prefix="/feedback", tags=["feedback"])
app.include_router(followups.router, prefix="/followups", tags=["followups"])
app.include_router(analytics.router, prefix="/analytics", tags=["analytics"])


@app.get("/")
def read_root():
    return {"message": "SRJ API is running"}


