// Theme Management
function toggleTheme() {
    const currentTheme = document.documentElement.getAttribute('data-theme');
    const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
    
    document.documentElement.setAttribute('data-theme', newTheme);
    localStorage.setItem('theme', newTheme);
    
    // Update theme icon
    const themeIcon = document.querySelector('.theme-icon');
    if (themeIcon) {
        themeIcon.textContent = newTheme === 'dark' ? '☀️' : '🌙';
    }
}

function loadSavedTheme() {
    const savedTheme = localStorage.getItem('theme') || 'light';
    document.documentElement.setAttribute('data-theme', savedTheme);
    
    // Update theme icon
    const themeIcon = document.querySelector('.theme-icon');
    if (themeIcon) {
        themeIcon.textContent = savedTheme === 'dark' ? '☀️' : '🌙';
    }
}

// Initialize theme on page load
document.addEventListener('DOMContentLoaded', function() {
    loadSavedTheme();
    
    // Add event listener to theme toggle button
    const themeToggle = document.getElementById('theme-toggle');
    if (themeToggle) {
        themeToggle.addEventListener('click', toggleTheme);
    }
});


// Dynamic Form Field Rendering
function updateFormFields() {
    const letterTypeSelect = document.getElementById('letter-type');
    const dynamicFieldsContainer = document.getElementById('dynamic-fields');
    
    if (!letterTypeSelect || !dynamicFieldsContainer) return;
    
    const selectedType = letterTypeSelect.value;
    
    // Clear existing fields
    dynamicFieldsContainer.innerHTML = '';
    
    if (!selectedType || !TEMPLATES_CONFIG[selectedType]) return;
    
    const template = TEMPLATES_CONFIG[selectedType];
    const fields = template.fields || [];
    
    // Check if this is a custom letter
    const isCustomLetter = selectedType === 'custom_letter';
    
    // Common field configurations
    const fieldConfigs = {
        'sender_name': { label: 'Your Name', type: 'text', required: true, placeholder: 'John Doe' },
        'receiver_name': { label: 'Recipient Name', type: 'text', required: true, placeholder: 'Jane Smith' },
        'address': { label: 'Address', type: 'text', required: false, placeholder: 'City, State' },
        'date': { label: 'Date', type: 'date', required: true },
        'subject': { label: 'Subject', type: 'text', required: true, placeholder: isCustomLetter ? 'What is your letter about?' : 'Letter Subject' },
        'reason': { label: 'Reason', type: 'textarea', required: true, placeholder: 'Explain your reason...' },
        'purpose': { 
            label: isCustomLetter ? 'Your Letter Content (Describe what you want to say)' : 'Purpose', 
            type: 'textarea', 
            required: true, 
            placeholder: isCustomLetter ? 'Describe in detail what you want to communicate. Be specific about the type of letter you need and what you want to say...' : 'Explain the purpose...'
        },
        'duration': { label: 'Duration', type: 'text', required: false, placeholder: '3 days' },
        'account_type': { label: 'Account Type', type: 'text', required: false, placeholder: 'Savings' },
        'notes': { label: 'Additional Notes', type: 'textarea', required: false, placeholder: 'Any additional information...' }
    };
    
    // Add helpful hint for custom letters
    if (isCustomLetter) {
        const hint = document.createElement('div');
        hint.className = 'custom-letter-hint';
        hint.style.cssText = 'background: var(--bg-secondary); padding: 1rem; border-radius: 4px; margin-bottom: 1.5rem; border-left: 4px solid var(--primary-color);';
        hint.innerHTML = '<strong>💡 Tip:</strong> Describe exactly what kind of letter you need and what you want to say. The AI will adapt the tone and format based on your description!';
        dynamicFieldsContainer.appendChild(hint);
    }
    
    // Create form fields based on template
    fields.forEach(fieldName => {
        const config = fieldConfigs[fieldName];
        if (!config) return;
        
        const formGroup = document.createElement('div');
        formGroup.className = 'form-group';
        
        const label = document.createElement('label');
        label.setAttribute('for', fieldName);
        label.textContent = config.label + (config.required ? ' *' : '');
        
        let input;
        if (config.type === 'textarea') {
            input = document.createElement('textarea');
            input.rows = 4;
        } else {
            input = document.createElement('input');
            input.type = config.type;
        }
        
        input.id = fieldName;
        input.name = fieldName;
        input.required = config.required;
        
        // Add placeholder if available
        if (config.placeholder) {
            input.placeholder = config.placeholder;
        }
        
        formGroup.appendChild(label);
        formGroup.appendChild(input);
        dynamicFieldsContainer.appendChild(formGroup);
    });
}

// Initialize form field rendering
document.addEventListener('DOMContentLoaded', function() {
    const letterTypeSelect = document.getElementById('letter-type');
    if (letterTypeSelect) {
        letterTypeSelect.addEventListener('change', updateFormFields);
    }
});


// Form Validation and Submission
function validateForm(formData) {
    const requiredFields = ['letter_type', 'sender_name', 'receiver_name', 'date', 'subject'];
    const missingFields = [];
    
    requiredFields.forEach(field => {
        if (!formData[field] || formData[field].trim() === '') {
            missingFields.push(field);
        }
    });
    
    return {
        isValid: missingFields.length === 0,
        missingFields: missingFields
    };
}

function showLoadingState(show) {
    const submitBtn = document.getElementById('submit-btn');
    const btnText = submitBtn.querySelector('.btn-text');
    const loadingSpinner = submitBtn.querySelector('.loading-spinner');
    
    if (show) {
        btnText.style.display = 'none';
        loadingSpinner.style.display = 'inline-block';
        submitBtn.disabled = true;
    } else {
        btnText.style.display = 'inline';
        loadingSpinner.style.display = 'none';
        submitBtn.disabled = false;
    }
}

async function submitForm(event) {
    event.preventDefault();
    
    const form = document.getElementById('letter-form');
    const formData = new FormData(form);
    const data = {};
    
    formData.forEach((value, key) => {
        data[key] = value;
    });
    
    // Validate form
    const validation = validateForm(data);
    if (!validation.isValid) {
        alert('Please fill in all required fields: ' + validation.missingFields.join(', '));
        return;
    }
    
    // Show loading state
    showLoadingState(true);
    
    try {
        const response = await fetch('/generate', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });
        
        const result = await response.json();
        
        console.log('Generation result:', result);
        
        if (result.success) {
            // Save to session storage
            const letterData = {
                content: result.content,
                metadata: result.metadata,
                inputs: data
            };
            
            console.log('Saving to sessionStorage:', letterData);
            sessionStorage.setItem('currentLetter', JSON.stringify(letterData));
            
            // Save to history
            saveToHistory(result.content, data);
            
            // Redirect to output page or display inline
            window.location.href = '/output';
        } else {
            alert('Error: ' + result.error);
        }
    } catch (error) {
        alert('An error occurred: ' + error.message);
    } finally {
        showLoadingState(false);
    }
}

// Initialize form submission
document.addEventListener('DOMContentLoaded', function() {
    const letterForm = document.getElementById('letter-form');
    if (letterForm) {
        letterForm.addEventListener('submit', submitForm);
    }
});


// Local Storage Operations for History
function saveToHistory(content, inputs) {
    try {
        const history = getHistory();
        
        const historyItem = {
            id: Date.now().toString(),
            letter_type: inputs.letter_type,
            content: content,
            timestamp: new Date().toISOString(),
            inputs: inputs,
            subject: inputs.subject || 'Untitled Letter'
        };
        
        history.unshift(historyItem);
        
        // Limit history to 50 items
        if (history.length > 50) {
            history.pop();
        }
        
        localStorage.setItem('letterHistory', JSON.stringify(history));
    } catch (error) {
        console.error('Error saving to history:', error);
        // Handle quota exceeded error
        if (error.name === 'QuotaExceededError') {
            alert('Storage quota exceeded. Please clear some history.');
        }
    }
}

function getHistory() {
    try {
        const historyJson = localStorage.getItem('letterHistory');
        return historyJson ? JSON.parse(historyJson) : [];
    } catch (error) {
        console.error('Error loading history:', error);
        return [];
    }
}

function deleteHistoryItem(id) {
    try {
        const history = getHistory();
        const updatedHistory = history.filter(item => item.id !== id);
        localStorage.setItem('letterHistory', JSON.stringify(updatedHistory));
        return true;
    } catch (error) {
        console.error('Error deleting history item:', error);
        return false;
    }
}


// History Display Functionality
function loadHistory() {
    const history = getHistory();
    const historyList = document.getElementById('history-list');
    const emptyState = document.getElementById('empty-state');
    
    if (!historyList) return;
    
    if (history.length === 0) {
        historyList.style.display = 'none';
        if (emptyState) emptyState.style.display = 'block';
        return;
    }
    
    historyList.style.display = 'flex';
    if (emptyState) emptyState.style.display = 'none';
    
    displayHistory(history);
}

function displayHistory(history) {
    const historyList = document.getElementById('history-list');
    if (!historyList) return;
    
    historyList.innerHTML = '';
    
    // Sort by timestamp (newest first)
    const sortedHistory = history.sort((a, b) => 
        new Date(b.timestamp) - new Date(a.timestamp)
    );
    
    sortedHistory.forEach(item => {
        const historyItem = document.createElement('div');
        historyItem.className = 'history-item';
        
        const itemInfo = document.createElement('div');
        itemInfo.className = 'history-item-info';
        
        const title = document.createElement('div');
        title.className = 'history-item-title';
        title.textContent = item.subject;
        
        const meta = document.createElement('div');
        meta.className = 'history-item-meta';
        const date = new Date(item.timestamp);
        meta.textContent = `${TEMPLATES_CONFIG[item.letter_type]?.name || item.letter_type} • ${date.toLocaleDateString()} ${date.toLocaleTimeString()}`;
        
        itemInfo.appendChild(title);
        itemInfo.appendChild(meta);
        
        const actions = document.createElement('div');
        actions.className = 'history-item-actions';
        
        const viewBtn = document.createElement('button');
        viewBtn.className = 'btn btn-primary';
        viewBtn.textContent = 'View';
        viewBtn.onclick = () => viewLetter(item);
        
        const deleteBtn = document.createElement('button');
        deleteBtn.className = 'btn btn-outline';
        deleteBtn.textContent = 'Delete';
        deleteBtn.onclick = () => {
            if (confirm('Are you sure you want to delete this letter?')) {
                deleteHistoryItem(item.id);
                loadHistory();
            }
        };
        
        actions.appendChild(viewBtn);
        actions.appendChild(deleteBtn);
        
        historyItem.appendChild(itemInfo);
        historyItem.appendChild(actions);
        
        historyList.appendChild(historyItem);
    });
}

function viewLetter(item) {
    sessionStorage.setItem('currentLetter', JSON.stringify({
        content: item.content,
        metadata: {
            letter_type: item.letter_type,
            timestamp: item.timestamp
        },
        inputs: item.inputs
    }));
    window.location.href = '/output';
}


// Output Page Interactions
function copyToClipboard() {
    const letterContent = document.getElementById('letter-content');
    if (!letterContent) return;
    
    const text = letterContent.textContent;
    
    navigator.clipboard.writeText(text).then(() => {
        showConfirmationMessage('Copied to clipboard!');
    }).catch(err => {
        console.error('Failed to copy:', err);
        alert('Failed to copy to clipboard');
    });
}

function showConfirmationMessage(message) {
    const confirmationMsg = document.getElementById('confirmation-message');
    if (!confirmationMsg) return;
    
    confirmationMsg.textContent = message;
    confirmationMsg.style.display = 'block';
    
    setTimeout(() => {
        confirmationMsg.style.display = 'none';
    }, 3000);
}

async function downloadPDF() {
    const letterData = sessionStorage.getItem('currentLetter');
    if (!letterData) {
        alert('No letter data found');
        return;
    }
    
    const data = JSON.parse(letterData);
    
    try {
        const response = await fetch('/download-pdf', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                content: data.content,
                letter_type: data.metadata.letter_type
            })
        });
        
        if (response.ok) {
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `letter_${Date.now()}.pdf`;
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
            document.body.removeChild(a);
        } else {
            alert('Failed to generate PDF');
        }
    } catch (error) {
        console.error('Error downloading PDF:', error);
        alert('An error occurred while downloading PDF');
    }
}

async function regenerateLetter() {
    const letterData = sessionStorage.getItem('currentLetter');
    if (!letterData) {
        alert('No letter data found');
        return;
    }
    
    const data = JSON.parse(letterData);
    const loadingIndicator = document.getElementById('loading-indicator');
    
    if (loadingIndicator) {
        loadingIndicator.style.display = 'block';
    }
    
    try {
        const response = await fetch('/regenerate', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                letter_type: data.metadata.letter_type,
                inputs: data.inputs
            })
        });
        
        const result = await response.json();
        
        if (result.success) {
            // Update displayed content
            const letterContent = document.getElementById('letter-content');
            if (letterContent) {
                letterContent.textContent = result.content;
            }
            
            // Update session storage
            data.content = result.content;
            sessionStorage.setItem('currentLetter', JSON.stringify(data));
            
            showConfirmationMessage('Letter regenerated!');
        } else {
            alert('Error: ' + result.error);
        }
    } catch (error) {
        console.error('Error regenerating letter:', error);
        alert('An error occurred while regenerating');
    } finally {
        if (loadingIndicator) {
            loadingIndicator.style.display = 'none';
        }
    }
}

function goBack() {
    window.location.href = '/';
}

// Initialize output page interactions
document.addEventListener('DOMContentLoaded', function() {
    const copyBtn = document.getElementById('copy-btn');
    const downloadPdfBtn = document.getElementById('download-pdf-btn');
    const regenerateBtn = document.getElementById('regenerate-btn');
    const backBtn = document.getElementById('back-btn');
    
    if (copyBtn) copyBtn.addEventListener('click', copyToClipboard);
    if (downloadPdfBtn) downloadPdfBtn.addEventListener('click', downloadPDF);
    if (regenerateBtn) regenerateBtn.addEventListener('click', regenerateLetter);
    if (backBtn) backBtn.addEventListener('click', goBack);
});
