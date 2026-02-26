from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import process_salary  # adjust if your router import is different

app = FastAPI()

# Add CORS middleware - this allows custom headers like X-Summary-Data
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # or ["http://127.0.0.1:5500", "http://localhost:5500"] if you know the frontend port
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],  # This is critical - allows X-Summary-Data
    expose_headers=["X-Summary-Data"]  # Exposes custom headers to frontend JS
)

# Include your router
app.include_router(process_salary.router)

@app.get("/")
def read_root():
    return {"message": "Promoter Salary Backend is running"}