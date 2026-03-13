# SpendSense User Guide

## Getting Started

### 1. Create an account
Navigate to `http://localhost:3000` and register with your email and password.

### 2. Upload your first statement
Go to **Upload** in the sidebar. Drag and drop a CSV file exported from your bank.

Most major banks support CSV exports:
- **Chase:** Accounts → Download → CSV
- **Bank of America:** Transactions → Download → Microsoft Excel format (CSV)
- **Wells Fargo:** Account Activity → Download (Date range → CSV)
- **Any bank:** Look for "Export", "Download transactions", or "Account activity" in your online banking portal.

### 3. View your dashboard
After uploading, the Dashboard shows:
- **Income vs. Expenses** totals
- **Monthly Spending** bar chart
- **Category Breakdown** pie chart
- **Anomalies** (unusual charges automatically highlighted)

### 4. Explore transactions
The **Transactions** page lists all imported data. Filter by category or show only anomalies.

### 5. Set budgets
In the **Budgets** section, set monthly limits per category. SpendSense will track how you're doing against each goal.

### 6. Chat with your AI advisor
Open the **AI Advisor** tab and ask anything:
- "What's my biggest spending category?"
- "Any unusual transactions this month?"
- "How can I save on groceries?"
- "How much did I spend on dining in February?"

## Tips

- **Multiple uploads:** You can upload multiple CSV files. Transactions from all files are combined.
- **Anomaly detection:** Flags transactions that are statistically unusual (2.5σ above category average). Review these to catch fraud or billing errors.
- **OpenAI integration:** For richer AI responses, set `OPENAI_API_KEY` in `.env`. Without it, the app uses rule-based mock responses.

## Privacy

SpendSense is fully self-hosted. Your financial data never leaves your machine unless you configure an external database or deploy to a cloud provider.
