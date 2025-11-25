"""
AI Service Module for Letter Generation
Integrates with Kiro LLM API to generate professional letters
"""

import requests
import os
from datetime import datetime
from typing import Dict, Any
from services.templates_config import TEMPLATES

# Spell checking imports
try:
    from textblob import TextBlob
    SPELL_CHECK_AVAILABLE = True
except ImportError:
    SPELL_CHECK_AVAILABLE = False


def generate_letter(letter_type: str, inputs: Dict[str, Any]) -> Dict[str, Any]:
    """
    Generates letter content using Kiro LLM
    
    Args:
        letter_type: Type of letter to generate (e.g., "leave_application")
        inputs: Dictionary containing:
            - sender_name: Name of the letter sender
            - receiver_name: Name of the letter recipient
            - date: Letter date
            - subject: Letter subject line
            - purpose/reason: Main purpose or reason for the letter
            - notes: Additional notes or context (optional)
            - Other template-specific fields
    
    Returns:
        dict with 'success' boolean and 'content' or 'error' message
    """
    try:
        # Get template configuration
        template_config = TEMPLATES.get(letter_type)
        if not template_config:
            return {
                "success": False,
                "error": f"Invalid letter type: {letter_type}"
            }
        
        # Construct the AI prompt
        prompt = _construct_prompt(letter_type, template_config, inputs)
        
        # Call Kiro LLM API
        api_key = os.environ.get('KIRO_API_KEY', '')
        
        # Demo mode: If no API key, generate a mock letter
        if not api_key or api_key == 'your_api_key_here':
            return _generate_mock_letter(letter_type, template_config, inputs)
        
        # API configuration
        api_url = os.environ.get('KIRO_API_URL', 'https://api.kiro.ai/v1/generate')
        
        headers = {
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json'
        }
        
        payload = {
            'prompt': prompt,
            'temperature': 0.4,
            'max_tokens': 700,
            'model': 'gpt-3.5-turbo'
        }
        
        # Make API request with timeout
        response = requests.post(
            api_url,
            headers=headers,
            json=payload,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            letter_content = result.get('content', result.get('text', ''))
            
            if not letter_content:
                return {
                    "success": False,
                    "error": "AI service returned empty content"
                }
            
            return {
                "success": True,
                "content": letter_content,
                "metadata": {
                    "letter_type": letter_type,
                    "timestamp": datetime.now().isoformat(),
                    "inputs": inputs
                }
            }
        else:
            error_msg = f"API request failed with status {response.status_code}"
            try:
                error_data = response.json()
                error_msg = error_data.get('error', error_msg)
            except:
                pass
            
            return {
                "success": False,
                "error": error_msg
            }
    
    except requests.exceptions.Timeout:
        return {
            "success": False,
            "error": "Request timed out. Please try again."
        }
    except requests.exceptions.ConnectionError:
        return {
            "success": False,
            "error": "Could not connect to AI service. Please check your internet connection."
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"An unexpected error occurred: {str(e)}"
        }


def _correct_spelling(text: str) -> str:
    """
    Corrects spelling mistakes in text using TextBlob
    
    Args:
        text: Text with potential spelling errors
    
    Returns:
        Text with corrected spelling
    """
    if not text or not SPELL_CHECK_AVAILABLE:
        return text
    
    try:
        # Use TextBlob for spell checking
        blob = TextBlob(text)
        corrected = str(blob.correct())
        return corrected
    except Exception as e:
        # If spell checking fails, return original text
        return text


def _clean_and_format_text(text: str, is_name: bool = False, spell_check: bool = True) -> str:
    """
    Cleans, formats, and spell-checks user input text
    
    Args:
        text: Raw user input text
        is_name: Whether this is a person's name (for title case)
        spell_check: Whether to apply spell checking
    
    Returns:
        Cleaned, formatted, and spell-checked text
    """
    if not text:
        return text
    
    # Remove extra whitespace and normalize spaces
    text = ' '.join(text.split())
    
    # Apply spell checking if enabled (but not for names)
    if spell_check and not is_name and SPELL_CHECK_AVAILABLE:
        text = _correct_spelling(text)
    
    # Handle names specially - use title case
    if is_name:
        text = text.title()
        return text
    
    # For regular text, capitalize first letter of sentences
    sentences = text.split('. ')
    sentences = [s.strip().capitalize() if s else s for s in sentences]
    text = '. '.join(sentences)
    
    # Ensure first character is capitalized
    if text:
        text = text[0].upper() + text[1:] if len(text) > 1 else text.upper()
    
    # Remove trailing periods for subjects and short text
    if text.endswith('.') and len(text.split()) <= 10:
        text = text[:-1]
    
    return text


def _generate_mock_letter(letter_type: str, template_config: Dict[str, Any], inputs: Dict[str, Any]) -> Dict[str, Any]:
    """
    Generates a detailed, professional mock letter for demo purposes
    
    Args:
        letter_type: Type of letter
        template_config: Template configuration
        inputs: User input data
    
    Returns:
        dict with success and mock letter content
    """
    template_name = template_config.get('name', letter_type)
    
    # Clean and format all text inputs
    sender_name = _clean_and_format_text(inputs.get('sender_name', 'Sender'), is_name=True)
    receiver_name = _clean_and_format_text(inputs.get('receiver_name', 'Receiver'), is_name=True)
    # Address contains city names and proper nouns - don't spell check, but do format
    address = _clean_and_format_text(inputs.get('address', ''), is_name=True, spell_check=False)
    date = inputs.get('date', datetime.now().strftime('%B %d, %Y'))
    subject = _clean_and_format_text(inputs.get('subject', 'Subject'))
    purpose = _clean_and_format_text(inputs.get('purpose', inputs.get('reason', '')))
    notes = _clean_and_format_text(inputs.get('notes', ''))
    duration = _clean_and_format_text(inputs.get('duration', ''))
    account_type = _clean_and_format_text(inputs.get('account_type', ''))
    
    # Generate letter based on type
    letter_templates = {
        'leave_application': _generate_leave_application,
        'bonafide_certificate': _generate_bonafide_request,
        'fee_concession': _generate_fee_concession,
        'job_application': _generate_job_application,
        'internship_request': _generate_internship_request,
        'complaint_letter': _generate_complaint_letter,
        'permission_letter': _generate_permission_letter,
        'apology_letter': _generate_apology_letter,
        'bank_account_opening': _generate_bank_account_opening,
        'cheque_book_request': _generate_cheque_book_request,
        'custom_letter': _generate_custom_letter,
        # Informal letters
        'friendly_letter': _generate_friendly_letter,
        'invitation_letter': _generate_invitation_letter,
        'thank_you_letter': _generate_thank_you_letter,
        'congratulations_letter': _generate_congratulations_letter,
        'get_well_soon_letter': _generate_get_well_soon_letter
    }
    
    generator = letter_templates.get(letter_type, _generate_custom_letter)
    content = generator(sender_name, receiver_name, address, date, subject, purpose, notes, duration, account_type)
    
    return {
        "success": True,
        "content": content,
        "metadata": {
            "letter_type": letter_type,
            "timestamp": datetime.now().isoformat(),
            "inputs": inputs,
            "demo_mode": True
        }
    }


def _generate_leave_application(sender, receiver, address, date, subject, purpose, notes, duration, account_type):
    return f"""{date}

To,
{receiver}
{address if address else '[Institution/Organization Name]'}

Subject: {subject}

Respected Sir/Madam,

I am writing to formally request a leave of absence from {duration if duration else '[specify duration]'}. {purpose}

I have made arrangements to ensure that my responsibilities are covered during my absence. I have briefed my colleagues about the ongoing tasks and will be available via email for any urgent matters that may require my attention.

{notes if notes else 'I understand the importance of my role and have taken steps to minimize any disruption to the workflow. All pending assignments will be completed before my departure, and I will ensure a smooth transition.'}

I would be grateful if you could approve my leave application at your earliest convenience. I assure you that I will resume my duties with full dedication upon my return.

Thank you for your understanding and consideration.

Yours sincerely,
{sender}"""


def _generate_bonafide_request(sender, receiver, address, date, subject, purpose, notes, duration, account_type):
    return f"""{date}

To,
{receiver}
{address if address else '[Institution Name]'}

Subject: {subject}

Respected Sir/Madam,

I am {sender}, currently enrolled as a student at your esteemed institution. I am writing to request a bonafide certificate for the following purpose: {purpose}

This certificate is required for official documentation and verification purposes. I kindly request you to issue the bonafide certificate at your earliest convenience as the matter is time-sensitive.

{notes if notes else 'I have been a regular student maintaining good academic standing and have fulfilled all the requirements set by the institution. I would be grateful for your prompt assistance in this matter.'}

I am available to provide any additional information or documentation that may be required for processing this request.

Thank you for your time and consideration.

Yours faithfully,
{sender}"""


def _generate_fee_concession(sender, receiver, address, date, subject, purpose, notes, duration, account_type):
    return f"""{date}

To,
{receiver}
{address if address else '[Institution Name]'}

Subject: {subject}

Respected Sir/Madam,

I am {sender}, a student at your institution. I am writing to request a fee concession for the current academic term due to the following circumstances: {purpose}

I have been a dedicated student maintaining consistent academic performance. However, due to the current financial situation, it has become challenging for my family to meet the full fee requirements.

{notes if notes else 'I am committed to continuing my education and maintaining my academic standards. Any financial assistance or fee concession would be immensely helpful and greatly appreciated. I am willing to provide any supporting documents that may be required to process this request.'}

I sincerely hope you will consider my application favorably and grant me the requested concession. I assure you that I will continue to work hard and uphold the values of the institution.

Thank you for your understanding and support.

Yours respectfully,
{sender}"""


def _generate_job_application(sender, receiver, address, date, subject, purpose, notes, duration, account_type):
    return f"""{date}

To,
{receiver}
{address if address else '[Company Name]'}

Subject: {subject}

Dear {receiver},

I am writing to express my strong interest in the position mentioned in your job posting. {purpose}

With my background and skills, I am confident that I would be a valuable addition to your team. I have consistently demonstrated strong work ethic, adaptability, and a commitment to excellence in my previous roles.

{notes if notes else 'I am particularly drawn to this opportunity because it aligns perfectly with my career goals and allows me to contribute meaningfully to your organization. I am eager to bring my expertise and enthusiasm to your esteemed company.'}

I have attached my resume for your review, which provides detailed information about my qualifications and experience. I would welcome the opportunity to discuss how my skills and background align with your needs in an interview.

Thank you for considering my application. I look forward to hearing from you soon.

Sincerely,
{sender}"""


def _generate_internship_request(sender, receiver, address, date, subject, purpose, notes, duration, account_type):
    return f"""{date}

To,
{receiver}
{address if address else '[Company/Organization Name]'}

Subject: {subject}

Dear {receiver},

I am {sender}, and I am writing to express my keen interest in securing an internship opportunity with your esteemed organization. {purpose}

As a student eager to gain practical experience in the field, I believe that an internship at your organization would provide invaluable learning opportunities and help me develop essential professional skills.

{notes if notes else 'I am highly motivated, quick to learn, and committed to contributing positively to your team. I am confident that this internship will not only benefit my academic and professional growth but also allow me to add value to your organization through my dedication and fresh perspective.'}

I am available for {duration if duration else 'a flexible duration'} and would be grateful for the opportunity to discuss this further. I am happy to provide any additional information or documentation you may require.

Thank you for considering my request. I look forward to the possibility of working with your team.

Respectfully yours,
{sender}"""


def _generate_complaint_letter(sender, receiver, address, date, subject, purpose, notes, duration, account_type):
    return f"""{date}

To,
{receiver}
{address if address else '[Organization/Department Name]'}

Subject: {subject}

Dear Sir/Madam,

I am writing to bring to your attention a matter that requires immediate consideration and resolution. {purpose}

This issue has caused significant inconvenience and I believe it needs to be addressed promptly to prevent further complications. I have attempted to resolve this matter through other channels, but unfortunately, the issue persists.

{notes if notes else 'I trust that your organization values customer satisfaction and will take appropriate action to rectify this situation. I am confident that with your intervention, this matter can be resolved satisfactorily.'}

I would appreciate a prompt response regarding the steps that will be taken to address this complaint. I am available to provide any additional information or clarification that may be needed.

Thank you for your attention to this matter. I look forward to a swift resolution.

Yours sincerely,
{sender}"""


def _generate_permission_letter(sender, receiver, address, date, subject, purpose, notes, duration, account_type):
    return f"""{date}

To,
{receiver}
{address if address else '[Institution/Organization Name]'}

Subject: {subject}

Respected Sir/Madam,

I am {sender}, and I am writing to seek your permission for the following: {purpose}

I understand that this requires formal approval, and I assure you that all necessary precautions and arrangements will be made to ensure everything proceeds smoothly and responsibly.

{notes if notes else 'I have carefully considered all aspects of this request and am committed to adhering to all guidelines and regulations. I will ensure that this does not interfere with my regular responsibilities and commitments.'}

I would be grateful if you could grant me permission for the same. I am happy to discuss this matter further and provide any additional details you may require.

Thank you for your time and consideration.

Yours respectfully,
{sender}"""


def _generate_apology_letter(sender, receiver, address, date, subject, purpose, notes, duration, account_type):
    return f"""{date}

To,
{receiver}
{address if address else ''}

Subject: {subject}

Dear {receiver},

I am writing to sincerely apologize for {purpose}

I deeply regret my actions and the inconvenience or distress they may have caused. I take full responsibility for what happened and understand the impact it has had.

{notes if notes else 'I want to assure you that this was not intentional, and I am taking steps to ensure that such a situation does not occur again in the future. I value our relationship and hope that you can find it in your heart to forgive me.'}

I am committed to making amends and rebuilding the trust that may have been affected. Please let me know if there is anything I can do to rectify the situation.

Once again, I sincerely apologize and hope for your understanding.

Yours sincerely,
{sender}"""


def _generate_bank_account_opening(sender, receiver, address, date, subject, purpose, notes, duration, account_type):
    return f"""{date}

To,
The Branch Manager
{receiver}
{address if address else '[Bank Branch Address]'}

Subject: {subject}

Dear Sir/Madam,

I am writing to request the opening of a {account_type if account_type else 'savings'} account with your esteemed bank. {purpose}

I have been impressed by your bank's reputation for excellent customer service and comprehensive banking solutions. I believe that opening an account with your bank will meet my financial needs effectively.

{notes if notes else 'I am enclosing all the necessary documents as per your requirements, including proof of identity, proof of address, and recent photographs. I am also prepared to maintain the minimum balance as specified by the bank.'}

I would appreciate your assistance in completing the account opening process at your earliest convenience. Please let me know if any additional information or documentation is required.

Thank you for your time and cooperation.

Yours faithfully,
{sender}"""


def _generate_cheque_book_request(sender, receiver, address, date, subject, purpose, notes, duration, account_type):
    return f"""{date}

To,
The Branch Manager
{receiver}
{address if address else '[Bank Branch Address]'}

Subject: {subject}

Dear Sir/Madam,

I am {sender}, an account holder at your bank with account number [Account Number]. I am writing to request a new cheque book for my account. {purpose}

{notes if notes else 'My current cheque book is nearly exhausted, and I require a new one for my ongoing financial transactions. I have been a regular customer of your bank and have maintained my account in good standing.'}

I would be grateful if you could process this request at your earliest convenience and inform me once the cheque book is ready for collection. Alternatively, if home delivery is available, please arrange for the same.

Thank you for your prompt attention to this matter.

Yours sincerely,
{sender}"""


def _generate_custom_letter(sender, receiver, address, date, subject, purpose, notes, duration, account_type):
    """
    Generates a custom letter based on user's specific requirements.
    This is the most flexible template that adapts to any letter type.
    """
    # Determine tone based on content (check for formal keywords)
    formal_keywords = ['sir', 'madam', 'respected', 'application', 'request', 'formal', 'official']
    is_formal = any(keyword in purpose.lower() for keyword in formal_keywords) if purpose else True
    
    # Choose greeting based on tone
    if is_formal:
        greeting = f"Dear {receiver}," if receiver else "Dear Sir/Madam,"
        opening = "I hope this letter finds you well. I am writing to you regarding the following matter:"
        closing = "Thank you for your time and consideration. I look forward to your response."
        signature = f"Yours sincerely,\n{sender}"
    else:
        greeting = f"Dear {receiver}," if receiver else "Hi there,"
        opening = "I hope you're doing great! I wanted to reach out to you about:"
        closing = "Thanks so much for taking the time to read this. Looking forward to hearing from you!"
        signature = f"Best regards,\n{sender}"
    
    # Build the letter
    letter = f"""{date}

To,
{receiver if receiver else '[Recipient Name]'}
{address if address else ''}

Subject: {subject if subject else '[Your Subject]'}

{greeting}

{opening} {purpose if purpose else '[Describe your purpose here]'}

"""
    
    # Add notes/additional details if provided
    if notes:
        letter += f"{notes}\n\n"
    else:
        if is_formal:
            letter += "I believe this matter requires your attention and consideration. I have given this careful thought and would appreciate your guidance on how to proceed.\n\n"
        else:
            letter += "I'd really appreciate your thoughts on this. Let me know what you think!\n\n"
    
    # Add duration if provided (useful for time-sensitive matters)
    if duration:
        letter += f"Timeline: {duration}\n\n"
    
    # Closing
    letter += f"{closing}\n\n{signature}"
    
    return letter


def _construct_prompt(letter_type: str, template_config: Dict[str, Any], inputs: Dict[str, Any]) -> str:
    """
    Constructs the AI prompt from user inputs
    
    Args:
        letter_type: Type of letter
        template_config: Template configuration from TEMPLATES
        inputs: User input data
    
    Returns:
        Formatted prompt string for AI
    """
    template_name = template_config.get('name', letter_type)
    tone = template_config.get('tone', 'formal')
    
    # Extract key fields
    sender_name = inputs.get('sender_name', '')
    receiver_name = inputs.get('receiver_name', '')
    date = inputs.get('date', '')
    subject = inputs.get('subject', '')
    purpose = inputs.get('purpose', inputs.get('reason', ''))
    notes = inputs.get('notes', '')
    
    # Build the prompt
    prompt = f"""Generate a professional {template_name} with the following details:

Letter Type: {template_name}
Tone: {tone}
Sender Name: {sender_name}
Receiver Name: {receiver_name}
Date: {date}
Subject: {subject}
Purpose/Reason: {purpose}
"""
    
    # Add template-specific fields
    if 'duration' in inputs and inputs['duration']:
        prompt += f"Duration: {inputs['duration']}\n"
    
    if 'account_type' in inputs and inputs['account_type']:
        prompt += f"Account Type: {inputs['account_type']}\n"
    
    # Add additional notes if provided
    if notes:
        prompt += f"\nAdditional Notes: {notes}\n"
    
    prompt += """
Please generate a well-structured professional letter with:
1. Proper salutation
2. Clear subject line
3. Well-organized body paragraphs
4. Professional closing
5. Proper formatting with line breaks and indentation

The letter should be grammatically correct, professionally worded, and ready to use without editing.
"""
    
    return prompt



# Informal Letter Generators

def _generate_friendly_letter(sender, receiver, address, date, subject, purpose, notes, duration, account_type):
    return f"""{date}

Dear {receiver},

{subject if subject and subject != 'Subject' else 'Hope you\'re doing well!'}

Hey! I hope this letter finds you in great spirits. {purpose}

{notes if notes else 'I\'ve been thinking about you lately and wanted to reach out. It would be wonderful to catch up soon and hear all about what you\'ve been up to!'}

Looking forward to hearing from you soon. Take care and stay awesome!

Warm regards,
{sender}"""


def _generate_invitation_letter(sender, receiver, address, date, subject, purpose, notes, duration, account_type):
    return f"""{date}

Dear {receiver},

{subject if subject and subject != 'Subject' else 'You\'re Invited!'}

Hi there! I'm excited to invite you to {purpose}

{notes if notes else 'It would mean a lot to have you there! The event promises to be fun and memorable, and your presence would make it even more special.'}

Please let me know if you can make it. I really hope to see you there!

Looking forward to it,
{sender}"""


def _generate_thank_you_letter(sender, receiver, address, date, subject, purpose, notes, duration, account_type):
    return f"""{date}

Dear {receiver},

{subject if subject and subject != 'Subject' else 'Thank You!'}

I wanted to take a moment to express my heartfelt gratitude for {purpose}

{notes if notes else 'Your kindness and support have meant the world to me. I truly appreciate everything you\'ve done, and I\'m so grateful to have you in my life.'}

Thank you once again for being so wonderful. You\'re amazing!

With gratitude,
{sender}"""


def _generate_congratulations_letter(sender, receiver, address, date, subject, purpose, notes, duration, account_type):
    return f"""{date}

Dear {receiver},

{subject if subject and subject != 'Subject' else 'Congratulations!'}

I was thrilled to hear about {purpose}

{notes if notes else 'This is such a wonderful achievement, and you truly deserve all the success and happiness coming your way. I\'m so proud of you and excited to see what amazing things you\'ll accomplish next!'}

Wishing you continued success and joy. You\'re a star!

Cheers,
{sender}"""


def _generate_get_well_soon_letter(sender, receiver, address, date, subject, notes, duration, account_type):
    # For get well soon, we don't need purpose/reason
    return f"""{date}

Dear {receiver},

{subject if subject and subject != 'Subject' else 'Get Well Soon!'}

I was sorry to hear that you haven't been feeling well. I wanted to send you this note to let you know that you're in my thoughts.

{notes if notes else 'I hope you\'re taking good care of yourself and getting plenty of rest. Remember that everyone here is rooting for your speedy recovery. We miss you and can\'t wait to see you back to your energetic self!'}

Sending you lots of positive vibes and healing energy. Get well soon!

Take care,
{sender}"""
