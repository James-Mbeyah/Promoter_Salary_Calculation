from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import process_salary 

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],  
    expose_headers=["X-Summary-Data"]  
)

app.include_router(process_salary.router)

@app.get("/")
def read_root():
    return {"message": "Promoter Salary Backend is running"}