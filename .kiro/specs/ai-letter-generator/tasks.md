# Implementation Plan

- [x] 1. Set up project structure and core configuration


  - Create Flask application directory structure (app.py, templates/, static/, services/)
  - Set up templates_config.py with all letter type definitions and field mappings
  - Create requirements.txt with Flask, ReportLab/WeasyPrint, and testing dependencies
  - Initialize basic Flask app with configuration for Kiro LLM API
  - _Requirements: 1.1, 1.2, 1.5_

- [ ] 2. Implement backend core services
- [x] 2.1 Create AI service module


  - Implement ai_service.py with generate_letter() function
  - Build prompt construction logic that includes letter type, sender/receiver names, date, subject, purpose, and notes
  - Configure API calls with temperature 0.4 and max_tokens 600-800
  - Add error handling for API failures with structured error responses
  - _Requirements: 2.2, 2.3, 2.4, 3.4, 3.5, 3.6_


- [x] 2.2 Write property test for prompt completeness


  - **Property 9: Prompt completeness**
  - **Validates: Requirements 3.5**


- [x] 2.3 Create PDF service module

  - Implement pdf_service.py with generate_pdf() function
  - Configure PDF layout with proper margins, fonts, and page formatting
  - Add formatting preservation for line breaks and indentation
  - Implement filename generation with letter type and timestamp
  - _Requirements: 5.2, 5.4, 5.5, 5.6_


- [x] 2.4 Write property test for PDF filename format

  - **Property 18: PDF filename format**
  - **Validates: Requirements 5.5**

- [-] 3. Implement Flask routes and request handling


- [x] 3.1 Create home page route









  - Implement GET / route that renders index.html
  - Pass template configuration to template for dropdown population
  - _Requirements: 1.1, 6.1_


- [x] 3.2 Create letter generation route



  - Implement POST /generate route with input validation
  - Integrate ai_service to generate letter content
  - Handle validation errors and return appropriate error messages
  - Return generated letter with metadata
  - _Requirements: 1.3, 1.4, 2.2, 3.6_


- [x] 3.3 Write property test for valid input generation

  - **Property 2: Valid input generation**
  - **Validates: Requirements 1.3, 2.2**


- [x] 3.4 Write property test for invalid input rejection

  - **Property 3: Invalid input rejection**
  - **Validates: Requirements 1.4**




- [ ] 3.5 Create regeneration route
  - Implement POST /regenerate route that accepts previous inputs
  - Validate input data is present and complete
  - Call AI service with preserved input parameters
  - _Requirements: 8.1, 8.3, 8.4_




- [x] 3.6 Write property test for regeneration input preservation

  - **Property 24: Regeneration input preservation**
  - **Validates: Requirements 8.1, 8.4**


- [ ] 3.7 Create PDF download route
  - Implement POST /download-pdf route

  - Integrate pdf_service to generate PDF from letter content
  - Return PDF file with appropriate headers and filename

  - _Requirements: 5.2, 5.5_



- [ ] 3.8 Create history page route
  - Implement GET /history route that renders history.html

  - _Requirements: 4.2_

- [ ] 4. Build frontend templates and base layout
- [x] 4.1 Create base template


  - Implement base.html with common layout structure
  - Add header with "Universal Letter Generator" title
  - Include theme toggle button in header

  - Set up CSS and JavaScript includes
  - Create responsive container structure


  - _Requirements: 6.1, 7.1_

- [ ] 4.2 Create home page template
  - Implement index.html extending base.html



  - Add letter type dropdown populated from templates_config
  - Create dynamic form container for input fields
  - Add form submission button with loading state
  - _Requirements: 1.1, 1.2, 1.5, 6.3_

- [x] 4.3 Create output page template


  - Implement output.html extending base.html
  - Add letter display card with clear visual hierarchy
  - Include Copy, Download PDF, Regenerate, and Go Back buttons
  - Add confirmation message area for copy action


  - _Requirements: 5.1, 5.2, 6.4, 6.6, 8.1_

- [ ] 4.4 Create history page template
  - Implement history.html extending base.html
  - Add container for history list display


  - Include empty state message for no history
  - Add delete and view buttons for each history item
  - _Requirements: 4.2, 4.3, 4.4_

- [ ] 5. Implement CSS styling and theming
- [x] 5.1 Create base styles and theme variables


  - Implement style.css with CSS custom properties for light theme
  - Define dark theme variables using [data-theme="dark"] selector
  - Include variables for backgrounds, text colors, borders, and form elements
  - _Requirements: 7.2, 7.5_

- [ ] 5.2 Style form components and layout
  - Style dropdown, input fields, textareas, and buttons
  - Add hover and focus states for interactive elements
  - Implement responsive layout with media queries
  - Add loading indicator styles
  - _Requirements: 6.2, 6.3, 6.5_

- [x] 5.3 Style output and history pages


  - Style letter display card with proper typography
  - Style action buttons with clear visual hierarchy
  - Style history list items with timestamps
  - Add confirmation message styling
  - _Requirements: 5.3, 6.4_

- [ ] 6. Implement frontend JavaScript functionality
- [-] 6.1 Create theme management

  - Implement toggleTheme() function to switch between light/dark modes
  - Save theme preference to local storage
  - Load saved theme on page load
  - Apply theme to all UI elements
  - _Requirements: 7.2, 7.3, 7.4, 7.5_

- [ ] 6.2 Write property test for theme switching
  - **Property 21: Theme switching**
  - **Validates: Requirements 7.2**

- [ ] 6.3 Write property test for theme persistence
  - **Property 22: Theme persistence**
  - **Validates: Requirements 7.3, 7.4**

- [ ] 6.4 Create dynamic form field rendering
  - Implement updateFormFields() function to show/hide fields based on letter type
  - Map letter types to required field sets from templates_config
  - Clear form when letter type changes
  - _Requirements: 1.2, 1.5_

- [ ] 6.5 Write property test for template field mapping
  - **Property 1: Template field mapping**
  - **Validates: Requirements 1.2**

- [x] 6.6 Implement form validation and submission

  - Create validateForm() function for client-side validation
  - Implement submitForm() function with loading state management
  - Handle form submission via fetch API to /generate endpoint
  - Display validation errors for missing required fields
  - _Requirements: 1.3, 1.4, 6.2, 6.3_

- [x] 6.7 Create local storage operations for history


  - Implement saveToHistory() function to save generated letters
  - Create getHistory() function to retrieve all saved letters
  - Implement deleteHistoryItem() function to remove letters
  - Add timestamp and metadata to each saved letter
  - _Requirements: 4.1, 4.4, 4.5_

- [ ] 6.8 Write property test for history persistence round-trip
  - **Property 11: History persistence round-trip**
  - **Validates: Requirements 4.1, 4.5**

- [ ] 6.9 Write property test for history deletion
  - **Property 14: History deletion**
  - **Validates: Requirements 4.4**

- [x] 6.10 Implement history display functionality


  - Create loadHistory() function to retrieve and parse history from storage
  - Implement displayHistory() function to render history list in reverse chronological order
  - Add viewLetter() function to navigate to letter detail view
  - Handle empty history state
  - _Requirements: 4.2, 4.3_

- [ ] 6.11 Write property test for history chronological ordering
  - **Property 12: History chronological ordering**
  - **Validates: Requirements 4.2**

- [x] 6.12 Create output page interactions



  - Implement copyToClipboard() function with confirmation message
  - Create downloadPDF() function to call /download-pdf endpoint
  - Implement regenerate() function to call /regenerate with preserved inputs
  - Add loading indicators for async operations
  - _Requirements: 5.1, 5.2, 5.3, 8.1, 8.2, 8.3_

- [ ] 6.13 Write property test for clipboard copy
  - **Property 15: Clipboard copy**
  - **Validates: Requirements 5.1**

- [ ] 6.14 Write property test for regeneration content update
  - **Property 25: Regeneration content update**
  - **Validates: Requirements 8.3**

- [ ] 7. Implement input sanitization and security
  - Add input sanitization in Flask routes to prevent XSS attacks
  - Implement CSRF protection for form submissions
  - Validate and sanitize all user inputs on backend
  - Add rate limiting configuration for generation endpoints
  - _Requirements: 1.4, 3.6_

- [ ] 8. Add error handling and user feedback
  - Implement comprehensive error handling in all routes
  - Add user-friendly error messages for network failures
  - Handle local storage quota exceeded errors
  - Implement retry functionality for failed AI requests
  - Add timeout handling for long-running requests
  - _Requirements: 3.6, 6.2_

- [ ] 9. Final integration and testing checkpoint
  - Ensure all routes are properly connected to templates
  - Verify theme switching works across all pages
  - Test complete user flow from form submission to PDF download
  - Verify history management works end-to-end
  - Test error scenarios and recovery flows
  - Ensure all tests pass, ask the user if questions arise
