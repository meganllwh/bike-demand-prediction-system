# Use Python 3.11
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Copy frontend requirements
COPY frontend/requirements.txt requirements.txt

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy frontend application
COPY frontend/app.py .

# Expose Streamlit port
EXPOSE 8501

# Start Streamlit
CMD ["streamlit", "run", "app.py", "--server.address=0.0.0.0", "--server.port=8501"]
