from pydantic import BaseModel

class CustomerCreate(BaseModel):
    gender: str
    seniorcitizen: int
    partner: str
    dependents: str
    tenure: int
    phoneservice: str
    multiplelines: str
    internetservice: str
    onlinesecurity: str
    onlinebackup: str
    deviceprotection: str
    techsupport: str
    streamingtv: str
    streamingmovies: str
    contract: str
    paperlessbilling: str
    paymentmethod: str
    monthlycharges: float
    totalcharges: float
    
from typing import Optional

class CustomerUpdate(BaseModel):
    SeniorCitizen: Optional[int] = None
    tenure: Optional[int] = None
    MonthlyCharges: Optional[float] = None
    totalcharges: Optional[float] = None