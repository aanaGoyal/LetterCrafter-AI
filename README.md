# ✨ LetterCrafter AI

*Your AI-powered writing assistant that crafts perfect letters in seconds*

A Flask-based web application that generates professional letters using AI, with automatic spell-checking, formatting, and PDF export.

## ✨ Features

- 📝 **16 Letter Templates** - 11 formal + 5 informal letter types
- 🤖 **AI-Powered Generation** - Smart, contextual letter content
- ✍️ **Auto Spell-Check** - Fixes typos automatically using TextBlob
- 🎨 **Smart Formatting** - Capitalizes names, fixes spacing, cleans text
- 📄 **PDF Export** - Professional PDF generation with ReportLab
- 💾 **History Management** - Save and access previous letters
- 🌓 **Light/Dark Themes** - Comfortable viewing in any lighting
- 📱 **Responsive Design** - Works on desktop, tablet, and mobile
- 🚀 **Demo Mode** - Works offline without API keys

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Create a `.env` file based on `.env.example`:
```bash
cp .env.example .env
```

3. Add your Kiro API key to the `.env` file

4. Run the application:
```bash
python app.py
```

5. Open your browser and navigate to `http://localhost:5000`

## Project Structure

```
.
├── app.py                  # Main Flask application
├── services/
│   ├── __init__.py
│   ├── templates_config.py # Letter template configurations
│   ├── ai_service.py       # AI integration service
│   └── pdf_service.py      # PDF generation service
├── templates/              # HTML templates
├── static/
│   ├── css/               # Stylesheets
│   └── js/                # JavaScript files
├── tests/                 # Test files
└── requirements.txt       # Python dependencies
```

## Testing

Run tests with pytest:
```bash
pytest
```

## License

MIT
