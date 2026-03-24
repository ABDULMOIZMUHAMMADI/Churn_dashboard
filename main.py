from fastapi import FastAPI,Depends
from database import engine,get_db
from models import Base,Customer,Prediction
from user_input import router
from sqlalchemy.orm import Session
from schemas import CustomerUpdate
from joblib import load

model = load("model.pkl")


Base.metadata.create_all(engine)

app=FastAPI()

app.include_router(router)

@app.get("/")
def home():
    return {"welcome to the home page"}

@app.get("/get_customers")
def get_customers(db:Session=Depends(get_db)):
    customers = db.query(Customer).all()
    predictions = db.query(Prediction).all()
    return {"customers" : customers , "predictions" : predictions}


@app.get("/dashboard")
def dashboard(db:Session=Depends(get_db)):
    customers = db.query(Customer).all()
    predictions = db.query(Prediction).all()

    yes=0
    no=0
    for p in predictions:
        if p.prediction == "No":
            no+=1
        else:
            yes+=1

    percentage_of_churns = yes/len(predictions)

    sum=0

    for c in customers:
        sum += c.MonthlyCharges
    
    average_monthly_charges = sum / len(customers)

    high_risk_customers = db.query(Prediction).filter(Prediction.prediction == "Yes"
    ,Prediction.probability >="0.65").all()

    return {"customers" : len(customers) , "predictions" : len(predictions),
    "churn_yes":yes,"churn_no":no,"percentage_of_churn":percentage_of_churns,
    "average_monthly_charges":average_monthly_charges,"high_risk_customers":high_risk_customers}




import pandas as pd



@app.put("/update_and_predict/{id}")
def update_and_predict(id: int,data:CustomerUpdate, db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(Customer.id == id).first()
    if not customer:
        return {"error": "Customer not found"}

    for k,v in data.dict(exclude_unset=True).items():
        setattr(customer,k,v)

    db.commit()
    db.refresh(customer)

    customer.raw_data["seniorcitizen"]=data.SeniorCitizen
    customer.raw_data["tenure"]=data.tenure
    customer.raw_data["totalcharges"]=data.totalcharges
    customer.raw_data["monthlycharges"]=data.MonthlyCharges

    df = pd.DataFrame([customer.raw_data])

    prediction=str(model.predict(df)[0])
    probability = float(model.predict_proba(df)[0][1])

    prediction_db = db.query(Prediction).filter(Prediction.customer_id == id ).first()

    prediction_db.prediction = prediction
    prediction_db.probability = probability

    db.commit()

    return {"message": "Customer updated successfully", "customer": customer.raw_data ,"prediction" : prediction
    ,"probability" : probability}

    


@app.get("/get_customer/{id}")
def get_customer(id:int,db:Session=Depends(get_db)):
    customer = db.query(Customer).filter(Customer.id == id).first()
    return customer.raw_data