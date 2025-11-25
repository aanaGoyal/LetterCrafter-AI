# Project Structure and Conventions

## Directory Organization

```
.
├── app.py                      # Main Flask application with routes
├── requirements.txt            # Python dependencies
├── .env.example               # Environment variable template
├── services/                  # Backend service modules
│   ├── __init__.py
│   ├── templates_config.py   # Letter template definitions (TEMPLATES dict)
│   ├── ai_service.py         # AI/LLM integration
│   └── pdf_service.py        # PDF generation
├── templates/                 # Jinja2 HTML templates
│   └── index.html
├── static/                    # Static assets
│   ├── css/                  # Stylesheets
│   └── js/                   # JavaScript files
└── tests/                     # Test files
    ├── __init__.py
    ├── test_ai_service.py
    └── test_pdf_service.py
```

## Architecture Patterns

### Service Layer Pattern
- Business logic is separated into service modules under `services/`
- Each service has a single responsibility:
  - `ai_service.py`: AI prompt construction and API calls
  - `pdf_service.py`: PDF generation and formatting
  - `templates_config.py`: Configuration data (no logic)

### Configuration Management
- Letter templates defined in `TEMPLATES` dictionary in `templates_config.py`
- Each template has: name, fields list, and tone
- Environment variables managed via `.env` file (never commit this)
- API keys and secrets stored in environment variables

### Error Handling
- Services return structured dictionaries with `success` boolean
- Error responses include `error` key with user-friendly messages
- Comprehensive exception handling for network, timeout, and API errors

## Code Conventions

### Python Style
- Docstrings for all functions with Args and Returns sections
- Type hints used in function signatures: `Dict[str, Any]`, `Tuple[BytesIO, str]`
- Private functions prefixed with underscore: `_construct_prompt()`
- Imports organized: standard library, third-party, local modules

### Service Function Signatures
- AI service returns: `Dict[str, Any]` with success/error/content/metadata
- PDF service returns: `Tuple[BytesIO, str]` (buffer, filename)
- Validation functions return: `bool`

### Testing Conventions
- Property-based tests using Hypothesis for core business logic
- Test files mirror source structure: `test_ai_service.py` tests `ai_service.py`
- Property tests include feature/property comments linking to requirements
- Format: `# Feature: <name>, Property <num>: <description>`
- Unit tests supplement property tests for specific edge cases

### Flask Routes
- Route handlers in `app.py`
- Routes return rendered templates or JSON responses
- Session management via Flask's built-in session
- Configuration accessed via `app.config`

## Naming Conventions

- **Files**: snake_case (e.g., `ai_service.py`, `templates_config.py`)
- **Functions**: snake_case (e.g., `generate_letter()`, `validate_letter_content()`)
- **Variables**: snake_case (e.g., `letter_type`, `sender_name`)
- **Constants**: UPPER_SNAKE_CASE (e.g., `TEMPLATES`)
- **Classes**: PascalCase (when used)

## Key Design Decisions

1. **Local Storage for History**: Client-side storage avoids database complexity
2. **ReportLab for PDFs**: Provides fine-grained control over PDF formatting
3. **No Frontend Framework**: Vanilla JS keeps bundle size minimal
4. **Property-Based Testing**: Ensures correctness across input space
5. **Service Layer Separation**: Enables independent testing and reusability
