from fastapi import APIRouter,Depends
from schemas import CustomerCreate
import pandas as pd
from joblib import load
from database import session,get_db
from sqlalchemy.orm import Session 
from models import Customer,Prediction



preprocessor = load("preprocessor.pkl")
model = load("model.pkl")


router = APIRouter()

@router.post("/user_input")
def user_input(data:CustomerCreate,db:Session=Depends(get_db)):


    customer_dict = data.dict()
    customer_df = pd.DataFrame([customer_dict])
    prediction = model.predict(customer_df)
    probability = model.predict_proba(customer_df).max()

    new_customer=Customer(
        gender=data.gender,
        SeniorCitizen=data.seniorcitizen,
        tenure=data.tenure,
        MonthlyCharges=data.monthlycharges,
        Contract=data.contract,
        raw_data=data.dict()
    )       

    db.add(new_customer)
    db.commit()
    db.refresh(new_customer)

    new_prediction=Prediction(

        customer_id=new_customer.id,
        prediction=str(prediction[0]),
        probability=str(probability)
    )

    
    db.add(new_prediction)
    db.commit()
    db.refresh(new_prediction)

    return {
        "message": "Data received successfully",
        "prediction": prediction[0],
        "probability":probability
    }