from flask import Flask, render_template, request, jsonify, send_file, session
from datetime import datetime
import os
from dotenv import load_dotenv
from services.templates_config import TEMPLATES
from services.ai_service import generate_letter
from services.pdf_service import generate_pdf, validate_letter_content

load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')

# Configuration
app.config['KIRO_API_KEY'] = os.environ.get('KIRO_API_KEY', '')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size


def sanitize_input(text: str) -> str:
    """Sanitize user input to prevent XSS"""
    if not text:
        return ""
    # Basic HTML escaping
    return (text.replace('&', '&amp;')
                .replace('<', '&lt;')
                .replace('>', '&gt;')
                .replace('"', '&quot;')
                .replace("'", '&#x27;'))


@app.route('/')
def index():
    """Home page with letter type selection form"""
    return render_template('index.html', templates=TEMPLATES)


@app.route('/generate', methods=['POST'])
def generate():
    """Letter generation endpoint"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['letter_type', 'sender_name', 'receiver_name', 'date', 'subject']
        missing_fields = [field for field in required_fields if not data.get(field)]
        
        if missing_fields:
            return jsonify({
                'success': False,
                'error': f'Missing required fields: {", ".join(missing_fields)}'
            }), 400
        
        # Sanitize inputs
        inputs = {
            'sender_name': sanitize_input(data.get('sender_name', '')),
            'receiver_name': sanitize_input(data.get('receiver_name', '')),
            'address': sanitize_input(data.get('address', '')),
            'date': sanitize_input(data.get('date', '')),
            'subject': sanitize_input(data.get('subject', '')),
            'purpose': sanitize_input(data.get('purpose', data.get('reason', ''))),
            'reason': sanitize_input(data.get('reason', '')),
            'notes': sanitize_input(data.get('notes', '')),
            'duration': sanitize_input(data.get('duration', '')),
            'account_type': sanitize_input(data.get('account_type', ''))
        }
        
        letter_type = data.get('letter_type')
        
        # Validate letter type
        if letter_type not in TEMPLATES:
            return jsonify({
                'success': False,
                'error': 'Invalid letter type'
            }), 400
        
        # Generate letter using AI service
        result = generate_letter(letter_type, inputs)
        
        if result['success']:
            return jsonify(result), 200
        else:
            return jsonify(result), 500
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'An unexpected error occurred: {str(e)}'
        }), 500


@app.route('/regenerate', methods=['POST'])
def regenerate():
    """Regeneration route with preserved inputs"""
    try:
        data = request.get_json()
        
        # Validate that inputs are present
        if not data.get('inputs'):
            return jsonify({
                'success': False,
                'error': 'No input data provided for regeneration'
            }), 400
        
        inputs = data['inputs']
        letter_type = data.get('letter_type')
        
        # Validate letter type
        if not letter_type or letter_type not in TEMPLATES:
            return jsonify({
                'success': False,
                'error': 'Invalid or missing letter type'
            }), 400
        
        # Generate letter using AI service with preserved inputs
        result = generate_letter(letter_type, inputs)
        
        if result['success']:
            return jsonify(result), 200
        else:
            return jsonify(result), 500
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'An unexpected error occurred: {str(e)}'
        }), 500


@app.route('/download-pdf', methods=['POST'])
def download_pdf():
    """PDF download route"""
    try:
        data = request.get_json()
        
        letter_content = data.get('content', '')
        letter_type = data.get('letter_type', 'letter')
        
        # Validate letter content
        if not validate_letter_content(letter_content):
            return jsonify({
                'success': False,
                'error': 'Invalid or empty letter content'
            }), 400
        
        # Generate PDF
        pdf_buffer, filename = generate_pdf(letter_content, letter_type)
        
        # Send file
        return send_file(
            pdf_buffer,
            mimetype='application/pdf',
            as_attachment=True,
            download_name=filename
        )
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'PDF generation failed: {str(e)}'
        }), 500


@app.route('/output')
def output():
    """Output page display"""
    return render_template('output.html')


@app.route('/history')
def history():
    """History page display"""
    return render_template('history.html')


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
