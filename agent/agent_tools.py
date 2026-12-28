import json
import os
from pathlib import Path
import requests
from langchain.tools import tool
from rag.rag_pipeline import retrieve_documents
from database import save_record

# Project folder
BASE_DIR = Path(__file__).resolve().parents[1]

# Prediction environment
PREDICTION_API_URL = os.getenv(
    "PREDICTION_API_URL",
    "http://127.0.0.1:8000/predict"
)

# Tool 1: Predict bike-sharing demand
@tool
def predict_bike_demand(
    season: int,
    mnth: int,
    hr: int,
    holiday: int,
    weekday: int,
    workingday: int,
    weathersit: int,
    temp: float,
    hum: float,
    windspeed: float
) -> str:
    """
    Predict the number of bike rentals using the trained
    machine learning model through the FastAPI endpoint.

    Temperature, humidity and windspeed must use the
    normalized values expected by the prediction API.
    """

    input_data = {
        "season": season,
        "mnth": mnth,
        "hr": hr,
        "holiday": holiday,
        "weekday": weekday,
        "workingday": workingday,
        "weathersit": weathersit,
        "temp": temp,
        "hum": hum,
        "windspeed": windspeed
    }

    try:
        response = requests.post(
            PREDICTION_API_URL,
            json=input_data,
            timeout=30
        )

        response.raise_for_status()
        return json.dumps(response.json())
    except requests.RequestException as error:
        return f"Prediction API error: {str(error)}"


# Tool 2: Retrieve bike-sharing knowledge
@tool
def retrieve_bike_knowledge(question: str) -> str:
    """
    Retrieve relevant information from the bike-sharing
    planning documents using the RAG pipeline.
    """

    try:
        documents = retrieve_documents(question, top_k=4)
        if not documents:
            return "No relevant documents were retrieved."
        results = []

        for doc in documents:
            results.append({
                "source": doc["source"],
                "page": doc["page"],
                "text": doc["text"]
            })
        return json.dumps(results)
    except Exception as error:
        return f"Retrieval error: {str(error)}"


# Tool 3: Save the interaction to MongoDB
@tool
def save_agent_record(user_request: str, agent_response: str) -> str:
    """
    Save the user's request and the agent's final response
    into MongoDB.
    """

    try:
        record_id = save_record(
            record_type="agent",
            user_request=user_request,
            response=agent_response
        )
        return (
            f"Record saved successfully. "
            f"Record ID: {record_id}"
        )
    except Exception as error:
        return f"Database error: {str(error)}"

# List of tools available to the AI agent
agent_tools = [
    predict_bike_demand,
    retrieve_bike_knowledge,
    save_agent_record
]
