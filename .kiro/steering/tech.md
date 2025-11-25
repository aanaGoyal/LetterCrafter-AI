# Technology Stack

## Backend

- **Framework**: Flask 3.0.0
- **Python Version**: 3.x
- **PDF Generation**: ReportLab 4.0.7
- **HTTP Client**: requests 2.31.0
- **Environment Management**: python-dotenv 1.0.0

## Frontend

- **HTML Templates**: Jinja2 (Flask templating)
- **CSS**: Custom CSS with CSS variables for theming
- **JavaScript**: Vanilla JavaScript (no frameworks)
- **Storage**: Browser localStorage for history management

## Testing

- **Framework**: pytest 7.4.3
- **Flask Testing**: pytest-flask 1.3.0
- **Property-Based Testing**: hypothesis 6.92.1

## External Services

- **AI Service**: Kiro LLM API (GPT-3.5-turbo)
- **API Configuration**: Environment variables via .env file

## Common Commands

### Setup and Installation
```bash
# Install dependencies
pip install -r requirements.txt

# Create environment file
cp .env.example .env
# Then edit .env to add KIRO_API_KEY
```

### Running the Application
```bash
# Development server
python app.py

# Application runs on http://localhost:5000
```

### Testing
```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_ai_service.py

# Run with verbose output
pytest -v

# Run property-based tests only
pytest -k "test_" -v
```

### Development Notes

- Flask runs in debug mode by default (see app.py)
- Server listens on all interfaces (0.0.0.0) port 5000
- Hot reload is enabled in development mode
