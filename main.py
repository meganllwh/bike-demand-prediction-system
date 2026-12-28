import json
import pandas as pd
import numpy as np
import joblib
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from database import save_record, records_collection
from pathlib import Path

# Create the FastAPI application
app = FastAPI()

# Load saved model and preprocessing objects
BASE_DIR = Path(__file__).resolve().parent

model_package = joblib.load(
    BASE_DIR / "bike_demand_model.joblib"
)
model = model_package["model"]
encoder = model_package["encoder"]
scaler = model_package["scaler"]
categorical_features = model_package["categorical_features"]
numerical_features = model_package["numerical_features"]

# Define input variables
class BikeInput(BaseModel):
    season: int
    mnth: int
    hr: int
    holiday: int
    weekday: int
    workingday: int
    weathersit: int
    temp: float
    hum: float
    windspeed: float

# Define agent input
class AgentInput(BaseModel):
    message: str

class QuestionInput(BaseModel):
    question: str

# GET endpoint
@app.get("/model-info")
def home():
    return {"message": "Bike Sharing Demand Prediction API is running"}

# POST endpoint
@app.post("/predict")
def predict_demand(data: BikeInput):
    # Convert input into DataFrame
    input_data = pd.DataFrame([data.model_dump()])
    # Use the latest year available in the training dataset
    input_data["yr"] = 1
    # Apply the saved scaler
    input_scaled = scaler.transform(input_data[numerical_features])
    # Apply the saved encoder
    input_encoded = encoder.transform(input_data[categorical_features])
    # Combine scaled and encoded variables
    input_processed = np.concatenate([input_scaled, input_encoded], axis=1)
    # Generate prediction
    prediction = model.predict(input_processed)[0]
    # Rental count cannot be negative
    prediction = max(0, prediction)
    predicted_rentals = round(float(prediction))
    # Save prediction to MongoDB
    save_record(
        record_type="prediction",
        user_request=data.model_dump(),
        response={
            "predicted_rentals": predicted_rentals
        },
        prediction=predicted_rentals
    )
    return {
        "predicted_rentals": predicted_rentals,
        "message": "Prediction successful"
    }

# AI Agent endpoint
@app.post("/agent")
def agent_chat(data: AgentInput):
    try:
        # Import and run the AI agent
        from agent.agent_pipeline import run_agent
        answer = run_agent(data.message)
        return {
            "user_message": data.message,
            "agent_response": answer
        }
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Agent error: {str(error)}"
        )

# RAG Question answering endpoint
@app.post("/ask")
def ask_question(data: QuestionInput):
    try:
        # Import the RAG question-answering function
        from rag.rag_pipeline import answer_question
        # Generate answer using retrieved documents
        result = answer_question(data.question)
        # Save question and answer to MongoDB
        save_record(
            record_type="document_qa",
            user_request=data.question,
            response=result["answer"],
            sources=result["sources"]
        )
        return {
            "question": data.question,
            "answer": result["answer"],
            "sources": result["sources"]
        }
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"RAG error: {str(error)}"
        )

# Add a history endpoint to verify MongoDB stores the records
@app.get("/history")
def get_history():
    try:
        # Retrieve the latest 20 records
        records = list(
            records_collection.find()
            .sort("created_at", -1)
            .limit(20)
        )
        for record in records:
            record["_id"] = str(record["_id"])
            if "created_at" in record:
                record["created_at"] = (
                    record["created_at"].isoformat()
                )

         # Count all records stored in MongoDB
        total_records = records_collection.count_documents({})

        return {
            "total_records": total_records,
            "records": records
        }
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Database error: {str(error)}"
        )
