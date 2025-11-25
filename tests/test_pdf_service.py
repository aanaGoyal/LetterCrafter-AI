"""
Property-based tests for PDF Service
"""

import pytest
import re
from hypothesis import given, strategies as st
from services.pdf_service import generate_filename, validate_letter_content


# Feature: ai-letter-generator, Property 18: PDF filename format
# For any PDF download, the filename should include the letter type and timestamp in a consistent format.
@given(
    letter_type=st.text(min_size=1, max_size=50, alphabet=st.characters(whitelist_categories=('Lu', 'Ll'), min_codepoint=97, max_codepoint=122)).map(lambda x: x.lower().replace(' ', '_'))
)
def test_pdf_filename_format(letter_type):
    """
    Property test: For any PDF download, the filename should include 
    the letter type and timestamp in a consistent format.
    
    Validates: Requirements 5.5
    """
    # Act
    filename = generate_filename(letter_type)
    
    # Assert - Filename should have .pdf extension
    assert filename.endswith('.pdf'), f"Filename '{filename}' does not end with .pdf"
    
    # Assert - Filename should contain letter type (with underscores replaced by hyphens)
    clean_type = letter_type.replace('_', '-')
    assert clean_type in filename, f"Letter type '{clean_type}' not found in filename '{filename}'"
    
    # Assert - Filename should contain timestamp pattern (YYYYMMDD_HHMMSS)
    timestamp_pattern = r'\d{8}_\d{6}'
    assert re.search(timestamp_pattern, filename), \
        f"Timestamp pattern not found in filename '{filename}'"
    
    # Assert - Filename format should be: lettertype_timestamp.pdf
    expected_pattern = r'^[\w-]+_\d{8}_\d{6}\.pdf$'
    assert re.match(expected_pattern, filename), \
        f"Filename '{filename}' does not match expected format"


def test_filename_consistency():
    """
    Unit test: Verify that filenames are generated consistently
    """
    letter_type = "leave_application"
    
    # Generate multiple filenames
    filename1 = generate_filename(letter_type)
    filename2 = generate_filename(letter_type)
    
    # Both should have the same structure
    assert filename1.endswith('.pdf')
    assert filename2.endswith('.pdf')
    assert 'leave-application' in filename1
    assert 'leave-application' in filename2


def test_filename_special_characters():
    """
    Unit test: Verify that special characters in letter type are handled
    """
    letter_type = "job_application_letter"
    filename = generate_filename(letter_type)
    
    # Underscores should be replaced with hyphens
    assert 'job-application-letter' in filename
    assert filename.endswith('.pdf')


@given(
    content=st.text(min_size=50, max_size=5000)
)
def test_validate_letter_content_valid(content):
    """
    Property test: For any content with sufficient length, validation should pass
    
    Validates: Requirements 5.2
    """
    # Act
    is_valid = validate_letter_content(content)
    
    # Assert
    assert is_valid is True, f"Content with {len(content)} characters should be valid"


def test_validate_letter_content_empty():
    """
    Unit test: Empty content should be invalid
    """
    assert validate_letter_content("") is False
    assert validate_letter_content("   ") is False
    assert validate_letter_content(None) is False


def test_validate_letter_content_too_short():
    """
    Unit test: Very short content should be invalid
    """
    short_content = "Hi"
    assert validate_letter_content(short_content) is False
