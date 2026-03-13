# SpendSense API Reference

Interactive docs available at: `http://localhost:8000/docs` (Swagger UI) and `/redoc`.

## Authentication

All protected endpoints require a Bearer JWT token in the `Authorization` header:
```
Authorization: Bearer <access_token>
```

---

## Auth Endpoints

### POST /auth/register
Register a new user.

**Request:**
```json
{ "email": "user@example.com", "password": "secure123", "full_name": "Jane Doe" }
```
**Response:** `201` `{ "id": 1, "email": "user@example.com", "full_name": "Jane Doe", "is_active": true }`

---

### POST /auth/login
Login and receive a JWT.

**Request (form-urlencoded):**
```
username=user@example.com&password=secure123
```
**Response:** `{ "access_token": "eyJ...", "token_type": "bearer" }`

---

### GET /auth/me
Returns the current authenticated user.

---

## Transactions

### POST /transactions/upload
Upload a bank statement CSV.

**Request:** `multipart/form-data` with `file` field (CSV).

**Response:**
```json
{ "imported": 52, "skipped": 0, "anomalies_flagged": 2, "message": "Successfully imported 52 transactions (2 anomalies flagged)." }
```

---

### GET /transactions/
List transactions.

**Query params:**
- `category` (string) — filter by category
- `start_date` / `end_date` (YYYY-MM-DD) — date range
- `anomalies_only` (bool) — show only flagged anomalies
- `skip` / `limit` (int) — pagination

---

### GET /transactions/summary
Returns aggregated financial summary:
- totals (expenses, income, net)
- top 8 categories by spend
- monthly trend array
- anomaly list

---

### DELETE /transactions/{id}
Delete a transaction by ID.

---

## Budgets

### POST /budgets/
Create or update a monthly budget.

**Request:** `{ "category": "Dining", "monthly_limit": 300.0, "month": 3, "year": 2026 }`

---

### GET /budgets/
List all budgets for current user.

---

### DELETE /budgets/{id}
Delete a budget.

---

## AI Chat

### POST /chat/
Send a message to the AI finance advisor.

**Request:** `{ "message": "What's my biggest expense category?" }`

**Response:** `{ "reply": "Your biggest spending category is Shopping at $XXX.XX...", "history_length": 3 }`

---

### GET /chat/history
Retrieve conversation history (last 50 messages).

---

### DELETE /chat/history
Clear all chat history.

---

## System

### GET /health
Returns `{ "status": "ok", "version": "1.0.0", "env": "production" }`
