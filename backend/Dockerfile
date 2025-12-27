# Use an official Python runtime as a parent image
FROM python:3.10-slim

# Set the working directory in the container
WORKDIR /app

# Install system dependencies required for some python packages (e.g. scikit-learn, numpy)
# and 'whois' command if needed by the library (python-whois wrapper often needs the binary)
RUN apt-get update && apt-get install -y \
    build-essential \
    whois \
    && rm -rf /var/lib/apt/lists/*

# Copy the requirements file into the container
COPY requirements.txt .

# Install any needed packages specified in requirements.txt
RUN pip install --no-cache-dir -r requirements.txt
RUN pip install gunicorn

# Copy the rest of the application code
COPY . .

# Expose the port the app runs on
EXPOSE 8001

# Define environment variable
ENV PORT=8001
ENV REDIS_HOST=redis
ENV REDIS_PORT=6379

# Run the application using Gunicorn
CMD ["gunicorn", "--bind", "0.0.0.0:8001", "app:app"]
