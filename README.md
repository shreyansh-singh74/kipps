# Django Conversation Analysis

A Django REST Framework application for **post-conversation analysis** using deterministic rule-based logic. This system analyzes chat conversations between users and AI assistants to generate metrics like clarity, relevance, accuracy, sentiment, and more.

**⚠️ IMPORTANT:** This application uses **NO machine learning, NO AI APIs, NO external NLP libraries**. All logic is 100% deterministic and reproducible using only Python standard library and Django/DRF.

---

## Features

- **Rule-based Analysis**: 11 deterministic metrics calculated from conversation text
- **REST API**: Three endpoints for creating conversations, analyzing them, and viewing reports
- **Automated Processing**: Daily cron job to analyze unprocessed conversations
- **Comprehensive Testing**: 10 test cases covering all metric scenarios

---

## Metrics Calculated

1. **Clarity Score** (0-1): Based on sentence length, jargon, and hedge words
2. **Relevance Score** (0-1): Keyword overlap between user and AI messages
3. **Accuracy Score** (0-1): Detects contradictions and guessing
4. **Completeness Score** (0-1): Checks for outcomes and next steps
5. **Sentiment** (positive/neutral/negative): Based on positive/negative word counts
6. **Empathy Score** (0-1): Empathy phrases in relation to sentiment
7. **Response Time** (seconds + score): Mock timing based on message length
8. **Resolution** (boolean): Whether conversation reached closure
9. **Escalation Needed** (boolean): Multi-condition check for escalation
10. **Fallback Frequency** (int + score): Count of "I don't know" type phrases
11. **Overall Score** (0-1): Weighted average of all metrics

---

## Setup Instructions

### 1. Clone and Setup Virtual Environment

```bash
cd /home/shreyansh/coding/Dev/Internship/kipps
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Run Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 4. Create Superuser (Optional)

```bash
python manage.py createsuperuser
```

### 5. Run Development Server

```bash
python manage.py runserver
```

The API will be available at `http://localhost:8000/api/`

---

## API Endpoints

### 1. Create Conversation

**Endpoint:** `POST /api/conversations/`

**Description:** Upload a chat conversation as JSON array.

**Request Format (as per assignment):**

Send a raw JSON array of messages:

```json
[
  {"sender": "user", "message": "Hi, I need help with my order."},
  {"sender": "ai", "message": "Sure, can you please share your order ID?"},
  {"sender": "user", "message": "It's 12345."},
  {"sender": "ai", "message": "Thanks! Your order has been shipped and will arrive tomorrow."}
]
```

**Important Notes:**
- Send **ONLY** the array of messages
- Each message must have `sender` (either `"user"` or `"ai"`) and `message` (text)
- Title is auto-generated as `"Conversation {id}"`
- Order is automatically assigned based on array index

**Response (201 Created):**
```json
{
  "id": 1,
  "title": "Conversation 1",
  "created_at": "2025-11-11T10:30:00Z",
  "messages": [
    {
      "id": 1,
      "sender": "user",
      "message": "Hi, I need help with my order.",
      "order": 0
    },
    {
      "id": 2,
      "sender": "ai",
      "message": "Sure, can you please share your order ID?",
      "order": 1
    },
    {
      "id": 3,
      "sender": "user",
      "message": "It's 12345.",
      "order": 2
    },
    {
      "id": 4,
      "sender": "ai",
      "message": "Thanks! Your order has been shipped and will arrive tomorrow.",
      "order": 3
    }
  ]
}
```

**cURL Example:**
```bash
curl -X POST http://localhost:8000/api/conversations/ \
  -H "Content-Type: application/json" \
  -d '[
    {"sender": "user", "message": "Hi, I need help with my order."},
    {"sender": "ai", "message": "Sure, can you please share your order ID?"},
    {"sender": "user", "message": "Its 12345."},
    {"sender": "ai", "message": "Thanks! Your order has been shipped and will arrive tomorrow."}
  ]'
```

**Alternative Format (with custom title):**

You can also send with a title wrapper:
```json
{
  "title": "Order Support",
  "messages": [
    {"sender": "user", "message": "Hello"},
    {"sender": "ai", "message": "Hi there!"}
  ]
}
```

---

### 2. Analyze Conversation

**Endpoint:** `POST /api/analyse/`

**Description:** Trigger analysis on a specific conversation and generate all metrics.

**Request Body:**
```json
{
  "conversation_id": 1
}
```

**Response (201 Created):**
```json
{
  "id": 1,
  "conversation_id": 1,
  "conversation_title": "Conversation 1",
  "clarity_score": 1.0,
  "relevance_score": 0.45,
  "accuracy_score": 1.0,
  "completeness_score": 0.7,
  "sentiment": "positive",
  "empathy_score": 0.3,
  "avg_response_time_seconds": 25.0,
  "response_time_score": 1.0,
  "resolution": true,
  "escalation_needed": false,
  "fallback_frequency": 0,
  "overall_score": 0.80,
  "analyzed_at": "2025-11-11T10:35:00Z"
}
```

**cURL Example:**
```bash
curl -X POST http://localhost:8000/api/analyse/ \
  -H "Content-Type: application/json" \
  -d '{"conversation_id": 1}'
```

---

### 3. View Reports

**Endpoint:** `GET /api/reports/`

**Description:** List all conversation analyses with optional filters.

**Query Parameters:**
- `conversation_id` (optional): Filter by conversation ID
- `sentiment` (optional): Filter by sentiment (positive/neutral/negative)

**Response:**
```json
[
  {
    "id": 1,
    "conversation_id": 1,
    "conversation_title": "Conversation 1",
    "clarity_score": 1.0,
    "relevance_score": 0.45,
    "accuracy_score": 1.0,
    "completeness_score": 0.7,
    "sentiment": "positive",
    "empathy_score": 0.3,
    "avg_response_time_seconds": 25.0,
    "response_time_score": 1.0,
    "resolution": true,
    "escalation_needed": false,
    "fallback_frequency": 0,
    "overall_score": 0.80,
    "analyzed_at": "2025-11-11T10:35:00Z"
  }
]
```

**cURL Examples:**
```bash
# Get all reports
curl http://localhost:8000/api/reports/

# Filter by conversation
curl http://localhost:8000/api/reports/?conversation_id=1

# Filter by sentiment
curl http://localhost:8000/api/reports/?sentiment=positive
```

---

## Complete Workflow Example

### Step 1: Upload Conversation
```bash
curl -X POST http://localhost:8000/api/conversations/ \
  -H "Content-Type: application/json" \
  -d '[
    {"sender": "user", "message": "I need help with order 12345"},
    {"sender": "ai", "message": "I can help you with order 12345. Let me check."},
    {"sender": "user", "message": "Thanks!"},
    {"sender": "ai", "message": "Your order 12345 has been shipped."},
    {"sender": "user", "message": "Great! Thank you so much."}
  ]'
```

**Response:** Note the `id` field (e.g., `"id": 1`)

### Step 2: Analyze Conversation
```bash
curl -X POST http://localhost:8000/api/analyse/ \
  -H "Content-Type: application/json" \
  -d '{"conversation_id": 1}'
```

### Step 3: View All Reports
```bash
curl http://localhost:8000/api/reports/
```

---

## Cron Job Setup

The application includes a daily cron job to automatically analyze unprocessed conversations.

### Add Cron Job

```bash
python manage.py crontab add
```

This will schedule the analysis to run daily at midnight (00:00).

### List Active Cron Jobs

```bash
python manage.py crontab show
```

### Remove Cron Jobs

```bash
python manage.py crontab remove
```

### Manual Execution

You can manually run the analysis command anytime:

```bash
python manage.py analyze_unprocessed
```

This will:
1. Find all conversations without analysis
2. Analyze each one using the deterministic rules
3. Save results to database
4. Print summary (processed count, errors)

---

## Running Tests

Execute the test suite with all 10 test cases:

```bash
python manage.py test analysis
```

**Test Coverage:**
- T1: Resolved conversation
- T2: Angry user (negative sentiment + empathy)
- T3: Off-topic AI (low relevance)
- T4: Empathy case
- T5: Contradiction detection
- T6: Clarification loops
- T7: Fallback spam
- T8: Slow response (long messages)
- T9: Incomplete conversation
- T10: Non-English/neutral sentiment

All tests should pass (12/12 OK).

---

## Example Conversations for Testing

### Example 1: Resolved Support
```json
[
  {"sender": "user", "message": "Hi, I need help with my order."},
  {"sender": "ai", "message": "Sure, can you please share your order ID?"},
  {"sender": "user", "message": "It's 12345."},
  {"sender": "ai", "message": "Thanks! Your order has been shipped and will arrive tomorrow."}
]
```

### Example 2: Angry Customer
```json
[
  {"sender": "user", "message": "This is terrible! I'm so frustrated!"},
  {"sender": "ai", "message": "I'm sorry to hear that. I understand your frustration."},
  {"sender": "user", "message": "I want a refund now!"},
  {"sender": "ai", "message": "I apologize for the inconvenience. I'll process your refund right away."}
]
```

### Example 3: Unresolved Issue
```json
[
  {"sender": "user", "message": "My account is locked"},
  {"sender": "ai", "message": "Let me check that for you"},
  {"sender": "user", "message": "How long will this take?"},
  {"sender": "ai", "message": "I'm looking into it"}
]
```

---

## Project Structure

```
kipps/
├── kipps/
│   ├── settings.py          # Django settings with crontab config
│   ├── urls.py              # Main URL routing
│   └── wsgi.py
├── analysis/
│   ├── models.py            # Conversation, Message, ConversationAnalysis
│   ├── serializers.py       # DRF serializers with validation
│   ├── views.py             # API views
│   ├── urls.py              # API URL routing
│   ├── analysis.py          # Core rule-based analysis engine
│   ├── tests.py             # Test suite (T1-T10)
│   ├── admin.py             # Django admin configuration
│   └── management/
│       └── commands/
│           └── analyze_unprocessed.py  # Cron job command
├── manage.py
├── requirements.txt
├── README.md
├── .gitignore
└── db.sqlite3              # SQLite database (auto-created)
```

---

## Validation Rules

**Sender Validation:**
- Must be exactly `"user"` or `"ai"` (lowercase)

**Message Validation:**
- Must be non-empty string

**Conversation Validation:**
- Must have at least 1 message
- Title is auto-generated if not provided: `"Conversation {id}"`

**Message Ordering:**
- Messages always ordered by `order` field (auto-assigned)
- Critical for deterministic analysis

---

## Admin Interface

Access Django admin at `http://localhost:8000/admin/` to:
- View conversations
- View messages
- View analysis results
- Manually create/edit data

Create superuser first: `python manage.py createsuperuser`

---

## Dependencies

```
Django==4.2.7
djangorestframework==3.14.0
django-crontab==0.7.1
```

---

## Troubleshooting

### Issue: "order field required" error
**Solution:** Don't send `order` field - it's auto-assigned based on array index.

### Issue: "sender must be user or ai"
**Solution:** Use lowercase `"user"` or `"ai"` (not "User", "AI", "human", etc.)

### Issue: Cron job not running
**Solution:** 
```bash
python manage.py crontab remove
python manage.py crontab add
python manage.py crontab show
```

### Issue: Already analyzed error
**Solution:** Each conversation can only be analyzed once. Create a new conversation or delete the existing analysis from admin.

---

## License

This project is created for Kipps.AI internship assignment.
