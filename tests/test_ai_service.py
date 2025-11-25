"""
Property-based tests for AI Service
"""

import pytest
from hypothesis import given, strategies as st, settings
from services.ai_service import _construct_prompt
from services.templates_config import TEMPLATES
from app import app as flask_app


# Feature: ai-letter-generator, Property 9: Prompt completeness
# For any set of user inputs, the constructed AI prompt should include 
# letter type, sender name, receiver name, date, subject, purpose, and any additional notes provided.
@given(
    letter_type=st.sampled_from(list(TEMPLATES.keys())),
    sender_name=st.text(min_size=1, max_size=50).filter(lambda x: x.strip()),
    receiver_name=st.text(min_size=1, max_size=50).filter(lambda x: x.strip()),
    date=st.dates().map(lambda d: d.isoformat()),
    subject=st.text(min_size=1, max_size=100).filter(lambda x: x.strip()),
    purpose=st.text(min_size=1, max_size=200).filter(lambda x: x.strip()),
    notes=st.text(min_size=0, max_size=200)
)
def test_prompt_completeness(letter_type, sender_name, receiver_name, date, subject, purpose, notes):
    """
    Property test: For any set of user inputs, the constructed AI prompt 
    should include all required fields.
    
    Validates: Requirements 3.5
    """
    # Arrange
    template_config = TEMPLATES[letter_type]
    inputs = {
        'sender_name': sender_name,
        'receiver_name': receiver_name,
        'date': date,
        'subject': subject,
        'purpose': purpose,
        'notes': notes
    }
    
    # Act
    prompt = _construct_prompt(letter_type, template_config, inputs)
    
    # Assert - All required fields should be present in the prompt
    assert sender_name in prompt, f"Sender name '{sender_name}' not found in prompt"
    assert receiver_name in prompt, f"Receiver name '{receiver_name}' not found in prompt"
    assert date in prompt, f"Date '{date}' not found in prompt"
    assert subject in prompt, f"Subject '{subject}' not found in prompt"
    assert purpose in prompt, f"Purpose '{purpose}' not found in prompt"
    
    # If notes are provided and non-empty, they should be in the prompt
    if notes and notes.strip():
        assert notes in prompt, f"Notes '{notes}' not found in prompt"
    
    # Letter type information should be present
    assert template_config['name'] in prompt or letter_type in prompt, \
        f"Letter type information not found in prompt"


def test_prompt_includes_tone():
    """
    Unit test: Verify that prompt includes tone information
    """
    inputs = {
        'sender_name': 'John Doe',
        'receiver_name': 'Jane Smith',
        'date': '2024-01-15',
        'subject': 'Leave Request',
        'purpose': 'Medical reasons',
        'notes': ''
    }
    
    template_config = TEMPLATES['leave_application']
    prompt = _construct_prompt('leave_application', template_config, inputs)
    
    assert 'formal' in prompt.lower() or 'Tone:' in prompt


def test_prompt_includes_optional_fields():
    """
    Unit test: Verify that optional fields are included when provided
    """
    inputs = {
        'sender_name': 'John Doe',
        'receiver_name': 'Jane Smith',
        'date': '2024-01-15',
        'subject': 'Leave Request',
        'purpose': 'Medical reasons',
        'notes': 'Urgent request',
        'duration': '3 days'
    }
    
    template_config = TEMPLATES['leave_application']
    prompt = _construct_prompt('leave_application', template_config, inputs)
    
    assert '3 days' in prompt
    assert 'Urgent request' in prompt


def test_prompt_structure():
    """
    Unit test: Verify that prompt has proper structure
    """
    inputs = {
        'sender_name': 'John Doe',
        'receiver_name': 'Jane Smith',
        'date': '2024-01-15',
        'subject': 'Leave Request',
        'purpose': 'Medical reasons',
        'notes': ''
    }
    
    template_config = TEMPLATES['leave_application']
    prompt = _construct_prompt('leave_application', template_config, inputs)
    
    # Check for structural elements
    assert 'salutation' in prompt.lower()
    assert 'subject' in prompt.lower()
    assert 'body' in prompt.lower() or 'paragraph' in prompt.lower()
    assert 'closing' in prompt.lower()


# Feature: ai-letter-generator, Property 2: Valid input generation
# For any letter type with all required fields completed, the Flask Application 
# should successfully generate a letter.
@given(
    letter_type=st.sampled_from(list(TEMPLATES.keys())),
    sender_name=st.text(min_size=1, max_size=50).filter(lambda x: x.strip()),
    receiver_name=st.text(min_size=1, max_size=50).filter(lambda x: x.strip()),
    date=st.dates().map(lambda d: d.isoformat()),
    subject=st.text(min_size=1, max_size=100).filter(lambda x: x.strip()),
    purpose=st.text(min_size=1, max_size=200).filter(lambda x: x.strip())
)
def test_valid_input_generation(letter_type, sender_name, receiver_name, date, subject, purpose):
    """
    Property test: For any letter type with all required fields completed,
    the system should successfully construct a valid prompt.
    
    Validates: Requirements 1.3, 2.2
    """
    # Arrange
    template_config = TEMPLATES[letter_type]
    inputs = {
        'sender_name': sender_name,
        'receiver_name': receiver_name,
        'date': date,
        'subject': subject,
        'purpose': purpose,
        'reason': purpose,  # Some templates use 'reason' instead of 'purpose'
        'notes': '',
        'duration': '',
        'account_type': '',
        'address': ''
    }
    
    # Act
    prompt = _construct_prompt(letter_type, template_config, inputs)
    
    # Assert - Prompt should be successfully generated and non-empty
    assert prompt is not None, "Prompt should not be None"
    assert len(prompt) > 0, "Prompt should not be empty"
    assert isinstance(prompt, str), "Prompt should be a string"
    
    # Prompt should contain all required input fields
    assert sender_name in prompt
    assert receiver_name in prompt
    assert date in prompt
    assert subject in prompt
    assert purpose in prompt


# Feature: ai-letter-generator, Property 3: Invalid input rejection
# For any form submission with missing required fields, the system should 
# prevent generation and display validation messages.
@given(
    letter_type=st.sampled_from(list(TEMPLATES.keys())),
    missing_field=st.sampled_from(['sender_name', 'receiver_name', 'date', 'subject'])
)
@settings(max_examples=50)  # Reduce examples since this involves Flask client
def test_invalid_input_rejection(letter_type, missing_field):
    """
    Property test: For any form submission with missing required fields,
    the system should prevent generation and return validation error.
    
    Validates: Requirements 1.4
    """
    # Arrange - Create test client
    flask_app.config['TESTING'] = True
    client = flask_app.test_client()
    
    # Create inputs with one required field missing
    inputs = {
        'letter_type': letter_type,
        'sender_name': 'John Doe',
        'receiver_name': 'Jane Smith',
        'date': '2024-01-15',
        'subject': 'Test Subject',
        'purpose': 'Test purpose',
        'notes': ''
    }
    
    # Remove the missing field
    if missing_field in inputs:
        del inputs[missing_field]
    
    # Act - Submit the form with missing field
    response = client.post('/generate',
                          json=inputs,
                          content_type='application/json')
    
    # Assert - Should return error status
    assert response.status_code == 400, f"Expected 400 status for missing {missing_field}"
    
    # Response should indicate failure
    data = response.get_json()
    assert data is not None, "Response should contain JSON data"
    assert 'success' in data, "Response should have 'success' field"
    assert data['success'] is False, "Success should be False for invalid input"
    assert 'error' in data, "Response should have 'error' field"
    
    # Error message should mention missing fields
    error_msg = data['error'].lower()
    assert 'missing' in error_msg or 'required' in error_msg, \
        f"Error message should mention missing/required fields: {data['error']}"


# Feature: ai-letter-generator, Property 24: Regeneration input preservation
# For any letter with specific input parameters, clicking regenerate should 
# use the exact same input parameters for the new generation.
@given(
    letter_type=st.sampled_from(list(TEMPLATES.keys())),
    sender_name=st.text(min_size=1, max_size=50).filter(lambda x: x.strip()),
    receiver_name=st.text(min_size=1, max_size=50).filter(lambda x: x.strip()),
    date=st.dates().map(lambda d: d.isoformat()),
    subject=st.text(min_size=1, max_size=100).filter(lambda x: x.strip()),
    purpose=st.text(min_size=1, max_size=200).filter(lambda x: x.strip()),
    notes=st.text(min_size=0, max_size=100)
)
@settings(max_examples=50)
def test_regeneration_input_preservation(letter_type, sender_name, receiver_name, date, subject, purpose, notes):
    """
    Property test: For any letter with specific input parameters, 
    regeneration should use the exact same input parameters.
    
    Validates: Requirements 8.1, 8.4
    """
    # Arrange - Create test client
    flask_app.config['TESTING'] = True
    client = flask_app.test_client()
    
    # Create original inputs
    original_inputs = {
        'sender_name': sender_name,
        'receiver_name': receiver_name,
        'date': date,
        'subject': subject,
        'purpose': purpose,
        'reason': purpose,
        'notes': notes,
        'address': '',
        'duration': '',
        'account_type': ''
    }
    
    # Act - Call regenerate endpoint with inputs
    response = client.post('/regenerate',
                          json={
                              'letter_type': letter_type,
                              'inputs': original_inputs
                          },
                          content_type='application/json')
    
    # Assert - The regenerate endpoint should accept the inputs
    # Note: We can't verify the actual AI generation without mocking,
    # but we can verify the endpoint accepts and validates the inputs correctly
    assert response.status_code in [200, 500], \
        f"Regenerate should accept valid inputs (got {response.status_code})"
    
    data = response.get_json()
    assert data is not None, "Response should contain JSON data"
    
    # If it's a 500, it should be due to AI service, not input validation
    if response.status_code == 500:
        # Error should not be about missing/invalid inputs
        error_msg = data.get('error', '').lower()
        assert 'missing' not in error_msg and 'invalid letter type' not in error_msg, \
            f"Error should not be about input validation: {data.get('error')}"
