from fastapi import HTTPException
from dotenv import load_dotenv
import os

load_dotenv()

DATABASE_URL=os.getenv("DATABASE_URL")

if not  DATABASE_URL:
    raise HTTPException(status_code=400,detail="database url not found")