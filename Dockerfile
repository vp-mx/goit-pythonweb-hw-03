FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files from src
COPY src/ .

# Create storage directory
RUN mkdir -p storage

# Expose port 3000
EXPOSE 3000

# Run the application
CMD ["python", "main.py"]
