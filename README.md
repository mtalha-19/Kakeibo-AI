# 🏯 Kakeibo AI
### AI-Powered Personal Finance & Mindful Spending Assistant

> **Don't just ask where your money went. Understand why you spent it.**

Kakeibo AI is an intelligent personal finance application inspired by the traditional Japanese philosophy of **Kakeibo (家計簿)** — mindful money management.

It combines AI-powered financial insights, expense tracking, and reflective spending decisions to help users understand their financial habits, control unnecessary expenses, and build better saving habits.

---

## 🤝 Powered by DNotifier

We are proud to integrate **DNotifier** into Kakeibo AI.

DNotifier provides AI infrastructure designed to help developers build intelligent applications through capabilities such as:

- AI agent orchestration.
- Real-time messaging.
- Multi-model AI routing.
- Semantic memory.
- AI workflow coordination.

In Kakeibo AI, DNotifier supports our AI-powered financial intelligence experience, helping us bring intelligent financial analysis and personalized assistance into one application.

**Explore DNotifier:**

- 🌐 Official Website: https://www.dnotifier.com
- 💻 GitHub Organization: https://github.com/dnotifier-ai
- 📚 Documentation: https://dnotifier.gitbook.io/product-docs

We appreciate the DNotifier team for making AI infrastructure accessible to developers and enabling experimentation with intelligent applications.

---

## 🌸 The Idea Behind Kakeibo

Traditional budgeting focuses on tracking numbers. Kakeibo goes a step further by encouraging people to reflect on their spending decisions.

Kakeibo AI brings this philosophy into the modern world through artificial intelligence.

Instead of simply recording transactions, the application helps users understand:
- Where their money goes.
- Why they spend it.
- Which spending habits need attention.
- How they can save more effectively.
- Whether a planned purchase aligns with their financial goals.

---

## ✨ Key Features

### 1. 📊 Intelligent Financial Dashboard
A centralized overview of personal finances, including:
- Monthly income and expenses.
- Remaining balance.
- Savings progress.
- Monthly savings targets.
- Spending distribution.
- Recent transactions and financial trends.

### 2. 📖 Smart Expense Journal
Track and manage financial transactions with:
- Add, edit, and delete transactions.
- Income and expense tracking.
- Transaction descriptions and dates.
- Smart expense categorization.
- Spending history and filtering.

### 3. 🤖 AI Financial Behaviour Analyst
Understand financial habits through AI-powered analysis.

The analyst identifies:
- Spending patterns.
- Unusual increases in expenses.
- Frequently used spending categories.
- Recurring expenses.
- Potential unnecessary spending.
- Monthly financial behaviour.

### 4. 🧠 AI Kakeibo Financial Coach
An intelligent financial companion that helps users:
- Develop realistic saving strategies.
- Set financial goals.
- Reflect on spending habits.
- Improve budgeting decisions.
- Receive personalized financial guidance.

### 5. 🛒 Before You Spend — Signature Feature

A mindful purchasing assistant that encourages users to think before making a purchase.

Before buying something, users answer four reflective questions:

1. Do I really need it?
2. Can I afford it?
3. Will I actually use it?
4. How will I feel after buying it?

Kakeibo AI considers the user's financial position, savings goals, discretionary budget, and answers to provide a recommendation:

- Consider purchasing.
- Delay the purchase.
- Review your budget.

**The final decision always belongs to the user.**

### 6. 📅 Monthly Financial Reflection
A monthly review of:
- Total income.
- Total expenses.
- Savings.
- Highest spending category.
- Savings goal progress.
- Spending observations.
- Suggestions for the next month.

---

## 🏷️ The Four Kakeibo Categories

| Category | Description | Examples |
|---|---|---|
| Needs | Essential expenses | Rent, groceries, electricity |
| Wants | Discretionary spending | Shopping, gaming, restaurants |
| Culture | Learning and personal growth | Books, courses, museums |
| Unexpected | Unplanned expenses | Emergencies, repairs, urgent medical costs |

---

## 🛠️ Technology Stack

| Component | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Charts | Chart.js |
| Backend | Python, FastAPI |
| Data Validation | Pydantic |
| Database | SQLite |
| AI Infrastructure | DNotifier |
| Configuration | Python dotenv |

---

## 🏗️ System Architecture

```text
                 USER
                  |
                  v
          FRONTEND INTERFACE
          HTML / CSS / JavaScript
                  |
                  v
             FASTAPI
              BACKEND
                  |
          +-------+-------+
          |       |       |
          v       v       v
       SQLite   Financial  AI Services
       Database Calculations   |
                               v
                           DNotifier
                               |
                +--------------+--------------+
                |              |              |
                v              v              v
             Expense       Behaviour       Kakeibo
          Intelligence     Analyst          Coach
                |              |              |
                +--------------+--------------+
                               |
                               v
                        AI INSIGHTS
                               |
                               v
                         USER INTERFACE
```

---

## 📁 Project Structure

```text
kakeibo-ai/
│
├── backend/
│   ├── app/
│   │   ├── routes/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── ai/
│   │   ├── database/
│   │   └── main.py
│   │
│   └── requirements.txt
│
├── frontend/
│   ├── index.html
│   ├── css/
│   ├── js/
│   ├── assets/
│   └── mock/
│
├── docs/
│   ├── API_CONTRACT.md
│   ├── TEAM_WORKFLOW.md
│   └── DEMO_GUIDE.md
│
├── .env.example
├── .gitignore
└── README.md
```

---

## ⚙️ Getting Started

### Prerequisites

- Python 3.10 or later.
- Git.
- A modern web browser.
- A code editor such as VS Code.

### 1. Clone the Repository

```bash
git clone YOUR_REPOSITORY_URL
cd kakeibo-ai
```

### 2. Set Up the Backend

```bash
cd backend

python -m venv venv
```

Activate the environment.

**Windows:**
```bash
venv\Scripts\activate
```

**Linux / macOS:**
```bash
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create a `.env` file in the backend directory:

```env
DNOTIFIER_APP_ID=your_app_id
DNOTIFIER_SECRET=your_app_secret
```

Never commit your actual `.env` file to GitHub.

### 4. Run the Backend

```bash
uvicorn app.main:app --reload
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

### 5. Run the Frontend

Open `frontend/index.html` in your browser, or use the VS Code Live Server extension.

---

## 🔌 API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/transactions` | Add a transaction |
| GET | `/transactions` | Retrieve transactions |
| PUT | `/transactions/{id}` | Update a transaction |
| DELETE | `/transactions/{id}` | Delete a transaction |
| GET | `/dashboard` | Retrieve dashboard data |
| POST | `/ai/classify` | Classify an expense |
| POST | `/ai/analyze` | Analyze financial behaviour |
| POST | `/ai/coach` | Get AI financial guidance |
| POST | `/purchase/analyze` | Analyze a planned purchase |
| GET | `/reflection/monthly` | Generate monthly reflection |
| GET | `/health` | Check backend health |

*Endpoint availability depends on the implemented backend.*

---

## 🧠 How AI Is Used

Kakeibo AI uses DNotifier as its AI infrastructure integration.

Our AI functionality is designed around three core components:

- **Expense Intelligence:** Suggests appropriate spending categories.
- **Financial Behaviour Analyst:** Identifies patterns and generates financial observations.
- **Kakeibo Coach:** Provides reflective financial guidance and saving suggestions.

Financial calculations, balances, budget checks, and purchase recommendations are handled by deterministic application logic rather than relying on AI-generated arithmetic.

---

## 🔐 Security and Privacy

- API credentials are stored in environment variables.
- Sensitive credentials are never exposed in frontend JavaScript.
- Financial calculations are handled by application logic.
- AI recommendations are advisory, not financial decisions.
- User financial data should be handled responsibly.

---

## 👥 Team

**Developed as a collaborative hackathon project.**

| Team Member | Responsibility |
|---|---|
| Member 1 | Backend, Python, Database & AI Integration |
| Member 2 | Frontend, UI/UX & Application Experience |

---

## 🚀 Future Scope

- Multi-user authentication.
- Urdu language support.
- More advanced financial analytics.
- Recurring transaction detection.
- Smart savings challenges.
- Financial goal tracking.
- Exportable monthly reports.
- Mobile-friendly Progressive Web App.
- Personalized financial behaviour trends.

---

## 🙌 Acknowledgements

Special appreciation to the **DNotifier team** for providing AI infrastructure that supports developers in building intelligent applications.

Explore their work:

**[DNotifier on GitHub](https://github.com/dnotifier-ai)**

**[Official DNotifier Website](https://www.dnotifier.com)**

---

## 💡 Our Vision

We believe personal finance should not be just about controlling expenses.

It should be about understanding habits, making conscious decisions, and building a healthier relationship with money.

**Kakeibo AI — Spend Mindfully. Save Intelligently. Live Better.**

---

*Built with ❤️ and AI for the hackathon.*
