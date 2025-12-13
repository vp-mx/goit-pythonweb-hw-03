# GoIT Python Web - Homework 03

A simple Python web application with routing, form handling, and message storage using HTTP server and Jinja2 templating.

## Features

- HTTP server running on port 3000
- Static file serving (HTML, CSS, images)
_- Form submission with POST request handling
- Message storage in JSON format with timestamps
- Jinja2 templating for dynamic pages_
- Docker containerization with volume mounting

## Requirements

- Python 3.11+
- Jinja2 3.1.6

## Installation

1. Clone the repository:
```bash
git clone https://github.com/vp-mx/goit-pythonweb-hw-03.git
cd goit-pythonweb-hw-03
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Running the Application

### Local Development

Run the server directly from the src directory:
```bash
cd src
python main.py
```

The application will start on `http://localhost:3000`

### With Docker

Build and run using Docker Compose:
```bash
docker-compose up -d
```

Stop the container:
```bash
docker-compose down
```

Or build and run manually:
```bash
docker build -t goit-pythonweb-hw-03 .
docker run -p 3000:3000 -v $(pwd)/storage:/app/storage goit-pythonweb-hw-03
```

## Application Routes

- `/` - Home page with course information
- `/message.html` - Form page for submitting messages
- `/message` (POST) - Endpoint for form submission
- `/read` - Display all stored messages
- `/style.css` - Static CSS file
- `/logo.png` - Static logo image
- Any other route returns a 404 error page

## Data Storage

Messages are stored in `storage/data.json` with the following format:

```json
{
  "2025-12-03 22:23:53.283825": {
    "username": "John",
    "message": "Hello World"
  }
}
```

## Technologies Used

- Python 3 (http.server, BaseHTTPRequestHandler)
- Jinja2 templating engine
- Docker for containerization
