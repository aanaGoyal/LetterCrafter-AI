# Template configuration for all letter types

TEMPLATES = {
    "leave_application": {
        "name": "Leave Application",
        "fields": ["sender_name", "receiver_name", "address", "date", "subject", "reason", "duration", "notes"],
        "tone": "formal"
    },
    "bonafide_certificate": {
        "name": "Bonafide Certificate Request",
        "fields": ["sender_name", "receiver_name", "address", "date", "subject", "purpose", "notes"],
        "tone": "formal"
    },
    "fee_concession": {
        "name": "Fee Concession Request",
        "fields": ["sender_name", "receiver_name", "address", "date", "subject", "reason", "notes"],
        "tone": "formal"
    },
    "job_application": {
        "name": "Job Application Letter",
        "fields": ["sender_name", "receiver_name", "address", "date", "subject", "purpose", "notes"],
        "tone": "formal"
    },
    "internship_request": {
        "name": "Internship Request Letter",
        "fields": ["sender_name", "receiver_name", "address", "date", "subject", "purpose", "notes"],
        "tone": "formal"
    },
    "complaint_letter": {
        "name": "Complaint Letter",
        "fields": ["sender_name", "receiver_name", "address", "date", "subject", "reason", "notes"],
        "tone": "formal"
    },
    "permission_letter": {
        "name": "Permission Letter",
        "fields": ["sender_name", "receiver_name", "address", "date", "subject", "purpose", "notes"],
        "tone": "formal"
    },
    "apology_letter": {
        "name": "Apology Letter",
        "fields": ["sender_name", "receiver_name", "address", "date", "subject", "reason", "notes"],
        "tone": "formal"
    },
    "bank_account_opening": {
        "name": "Bank Account Opening",
        "fields": ["sender_name", "receiver_name", "address", "date", "subject", "account_type", "notes"],
        "tone": "formal"
    },
    "cheque_book_request": {
        "name": "Cheque Book Request",
        "fields": ["sender_name", "receiver_name", "address", "date", "subject", "notes"],
        "tone": "formal"
    },
    "custom_letter": {
        "name": "✍️ Custom Letter (Your Own Prompt)",
        "fields": ["sender_name", "receiver_name", "address", "date", "subject", "purpose", "notes"],
        "tone": "custom"
    },
    
    # Informal Letters
    "friendly_letter": {
        "name": "Friendly Letter",
        "fields": ["sender_name", "receiver_name", "address", "date", "subject", "purpose", "notes"],
        "tone": "informal"
    },
    "invitation_letter": {
        "name": "Invitation Letter",
        "fields": ["sender_name", "receiver_name", "address", "date", "subject", "purpose", "notes"],
        "tone": "informal"
    },
    "thank_you_letter": {
        "name": "Thank You Letter",
        "fields": ["sender_name", "receiver_name", "address", "date", "subject", "reason", "notes"],
        "tone": "informal"
    },
    "congratulations_letter": {
        "name": "Congratulations Letter",
        "fields": ["sender_name", "receiver_name", "address", "date", "subject", "reason", "notes"],
        "tone": "informal"
    },
    "get_well_soon_letter": {
        "name": "Get Well Soon Letter",
        "fields": ["sender_name", "receiver_name", "address", "date", "subject", "notes"],
        "tone": "informal"
    }
}
