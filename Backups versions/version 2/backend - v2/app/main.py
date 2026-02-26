from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware   # ← add this import

app = FastAPI(title="Promoter Salary Calculation Backend", version="1.0")

# Add CORS middleware – this allows requests from your frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",      # Live Server / VS Code port
        "http://localhost:5500",
        "*"                           # or use "*" for any origin during dev
    ],
    allow_credentials=True,
    allow_methods=["*"],              # allow POST, GET, etc.
    allow_headers=["*"],              # allow all headers
)

# Include your router
from app.routers import process_salary
app.include_router(process_salary.router)