from sqlalchemy import Column,String,Integer,DateTime,func,ForeignKey,Float,JSON
from sqlalchemy.orm import relationship
from database import Base

class Customer(Base):

    __tablename__ = "customers"

    id = Column(Integer,primary_key=True,index=True)
    gender = Column(String,nullable=False)
    SeniorCitizen = Column(Integer,nullable=False)
    tenure=Column(Integer,nullable=False)
    MonthlyCharges=Column(Float,nullable=False)
    Contract = Column(String,nullable=False)
    created_at= Column(DateTime,server_default=func.now())
    updated_at = Column(DateTime,server_default=func.now(),onupdate=func.now())
    raw_data = Column(JSON,nullable=False)

    predictions = relationship("Prediction",back_populates="customer")

class Prediction(Base):
    __tablename__="predictions"

    id=Column(Integer,primary_key=True,index=True)
    customer_id = Column(Integer,ForeignKey("customers.id"),nullable=False)
    prediction = Column(String,nullable=False)
    probability = Column(String,nullable=False)
    timestamp = Column(DateTime,server_default=func.now())

    customer = relationship("Customer",back_populates="predictions")