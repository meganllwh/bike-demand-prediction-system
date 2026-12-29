# AI-Powered Bike Sharing Demand Prediction and Advisory System

## 1. Project Overview
This project is a full-stack AI-powered bike-sharing application that combines machine learning, Retrieval-Augmented Generation (RAG) and an AI Agent to provide bike-sharing demand predictions and knowledge-based assistance.

The application provides three main functionalities:
1. **Bike Demand Prediction:** Predicts the number of bike rentals based on user-provided weather, time and calendar-related information using a trained Random Forest regression model.
2. **Document QnA:** Allows users to ask questions about bike-sharing planning and operations. The RAG pipeline retrieves relevant information from selected PDF documents and uses Gemini to generate answers based on the retrieved content.
3. **AI Agent:** Uses a Gemini-powered AI Agent that can select and call tools for bike demand prediction, document retrieval and saving interaction records.

The application uses Streamlit for the frontend, FastAPI for the backend, MongoDB for storing interaction records and ChromaDB for storing document embeddings. Docker and Docker Compose are used to containerise and manage the application services.

## 2. System Architecture
The application consists of three main services:
1. **Frontend:** Streamlit provides the user interface.
2. **Backend:** FastAPI handles API requests, machine learning predictions, RAG operations and AI Agent interactions.
3. **Database:** MongoDB stores user requests and results while ChromaDB stores document embeddings for semantic retrieval.

The frontend communicates with the backend through HTTP requests. The backend processes requests using the appropriate model or AI component and returns the results to the frontend.

## 3. Technologies Used
- Frontend: Streamlit 
- Backend: FastAPI 
- Programming Language: Python 
- Machine Learning: Scikit-learn, Random Forest Regression 
- Model Storage: Joblib 
- Large Language Model: Google Gemini API 
- AI Agent: LangChain 
- Text Embedding: Sentence Transformers (`all-MiniLM-L6-v2`) 
- Vector Database: ChromaDB 
- Document Processing: PyMuPDF and LangChain Text Splitters 
- Database: MongoDB 
- Containerisation: Docker 
- Multi-container Management: Docker Compose 

## 4. Prerequisites
Before running the application, install:
- Docker Desktop
- Docker Compose (included with Docker Desktop)
- A Google Gemini API key

## 5. Environment Configuration
The application requires a Gemini API key for LLM-based document question answering and AI Agent functionality.

A template file named `.env.example` is provided in the project root.

Step 1: Create the environment file
- Copy .env.example and rename the copied file to .env.

Step 2: Add your Gemini API key
- Open .env and replace the `your_gemini_api_key_here` with your own API key:
```env
GEMINI_API_KEY=your_gemini_api_key_here
MONGODB_URL=mongodb://localhost:27017/
```

## 6. Running the Application with Docker
### Step 1: Download the project
Download or clone the project repository and open the project folder in a terminal.

### Step 2: Configure the environment
Create the `.env` file as described in Section 5.

### Step 3: Download the Docker images
Run:
```bash
docker compose pull
```

This downloads the published frontend and backend images from Docker Hub.

### Step 4: Start the application
Run:
```bash
docker compose up -d
```

Docker Compose starts the Streamlit frontend, FastAPI backend and MongoDB services.
The backend waits for MongoDB to become healthy before starting, and the frontend waits for the backend to become healthy.

### Step 5: Access the application
Once the containers are running, open the following addresses in a web browser:
- Streamlit Frontend: http://localhost:8501 
- FastAPI Documentation: http://localhost:8000/docs 
- Application History API: http://localhost:8000/history 

### Step 6: Check container status
To check whether the services are running:
```bash
docker compose ps
```
The MongoDB and backend services should show a healthy status, while the frontend should be running.

To view logs from all services:
```bash
docker compose logs -f
```

To view backend logs only:
```bash
docker compose logs -f backend
```

### Step 7: Stop the application
To stop the running containers:
```bash
docker compose down
```

The persistent MongoDB and ChromaDB volumes are retained when the containers are stopped. Running docker compose up -d again will restart the application using the existing stored data.

## 7. Application Functionalities
### 7.1 Bike Demand Prediction
Users enter the relevant weather, time and calendar information through the Streamlit interface.

The input is sent to the FastAPI `/predict` endpoint where preprocessing is applied before the trained Random Forest model generates the predicted number of bike rentals.

### 7.2 Document QnA
Users submit questions related to bike-sharing planning and operations.

The RAG pipeline retrieves relevant document chunks from ChromaDB and supplies them as context to Gemini. The generated answer and retrieved document sources are returned to the user.

### 7.3 AI Agent
Users can submit natural-language requests to the AI Agent.

The agent uses Gemini to determine which tools are required. Depending on the request, it can:
- Predict bike-sharing demand.
- Retrieve information from the bike-sharing knowledge base.
- Combine prediction and document retrieval when necessary.
- Save the interaction in MongoDB.

## 8. Database Storage
Two databases are used in the application:
1. **MongoDB**
- Stores bike demand prediction requests and results.
- Stores document QnA questions and answers.
- Stores AI Agent requests and responses.
- Supports retrieval of previous interactions through the history endpoint.

2. **ChromaDB**
- Stores embedded document chunks.
- Supports semantic similarity search.
- Provides relevant document content to the RAG pipeline.

Both databases use persistent Docker volumes to retain stored data when containers are restarted.

## 9. Docker Hub Images
The application images are published on Docker Hub:
**Backend Repository:** 
https://hub.docker.com/r/meganllwh/bike-backend

**Frontend Repository:** 
https://hub.docker.com/r/meganllwh/bike-frontend

The images can be downloaded using:
```bash
docker pull meganllwh/bike-backend:1.0
docker pull meganllwh/bike-frontend:1.0
```

Alternatively, Docker Compose downloads the required images using:
```bash
docker compose pull
```

## 10. Security Considerations
- API keys are stored in environment variables rather than hard-coded in Python files.
- The `.env` file should not be included in public repositories or submitted source code.
- A `.env.example` file is provided as a template without actual credentials.
- Users should provide their own Gemini API key when setting up the application.

## 11. Conclusion
This project demonstrates the integration of machine learning, RAG and agentic AI within a full-stack bike-sharing application. By combining demand prediction, document-based question answering and AI Agent tool usage, the system provides users with both predictive and knowledge-based assistance.



