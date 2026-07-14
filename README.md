# 🧬 Aegis CRM – AI-First HCP Module

A premium, AI-first Customer Relationship Management (CRM) system designed for Life Sciences and pharmaceutical field representatives. The application provides two interface options for logging interactions with Healthcare Professionals (HCPs): a structured, validation-rich form and a conversational AI chat assistant powered by LangGraph and Groq (Gemma-2-9b-it & Llama-3.3-70b-versatile).

---

## 🚀 Key Features

- **Dual-Mode Log Interface**: Toggle seamlessly between:
  1. **Structured Log Form**: Validation-driven React interface with custom tag selection, sentiment indicators, and autocomplete product catalogs.
  2. **AI Conversational Assistant**: Chat interface allowing field reps to dictate, summarize, edit, and audit visits in natural language.
- **LangGraph AI Orchestration**: A multi-tool agent routing requests dynamically based on context.
- **Next Best Action recommendation Engine**: Recommends customized clinical assets and sales strategies.
- **Enterprise Design System**: Rich, responsive dark-mode styling utilizing Google Inter typography, glassmorphism panel headers, custom charts, and interactive confirmation modals.
- **Flexible DB Schema**: Out-of-the-box support for PostgreSQL and automatic SQLite fallback for zero-config testing.

---

## 🛠️ Technology Stack

### Frontend
- **Framework**: React (built with Vite)
- **State Management**: Redux (using Redux Toolkit)
- **Styling**: Vanilla CSS (Modern CSS variables, flexbox/grid layout, smooth animations, and typography from Google Fonts)
- **Icons**: Lucide React
- **Toast Notifications**: React Hot Toast

### Backend
- **Framework**: Python with FastAPI
- **AI Agent Framework**: LangGraph
- **LLM Engine**: Groq SDK (`gemma2-9b-it` and `llama-3.3-70b-versatile`)
- **Database ORM**: SQLAlchemy
- **Databases**: PostgreSQL (default) / SQLite (automatic fallback)

---

## 🤖 LangGraph Agent & Tools

The backend features a LangGraph workflow that manages HCP context, conversation history, and dynamically routes messages to five specialized tools:

1. **`log_interaction` (Mandatory)**: Parses natural language visit reports, extracts entities (HCP name, hospital, discussed products, sentiment, follow-up dates), and logs them to the database.
2. **`edit_interaction` (Mandatory)**: Parses conversational updates (e.g. *"change follow-up to next Monday for visit #3"*) and edits the database record accordingly.
3. **`search_hcp_profile`**: Searches the database for HCP details, contact information, prescribing levels, and displays recent interaction history.
4. **`summarize_notes`**: Cleans up messy raw audio transcripts or field notes into professional, structured CRM-ready narratives.
5. **`suggest_next_action`**: Evaluates past sentiment, concerns, and product interest to propose the next sales step, talking points, and clinical materials to bring.

---

## 📁 Repository Structure

```
ai/
├── backend/
│   ├── agent/
│   │   ├── __init__.py
│   │   ├── graph.py          # LangGraph graph definition
│   │   ├── state.py          # State schema
│   │   └── tools.py          # 5 core LangGraph tools
│   ├── models/
│   │   ├── __init__.py
│   │   ├── database.py       # SQLAlchemy setup with SQLite fallback
│   │   └── schemas.py        # Pydantic validation schemas
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── chat.py           # Chat API endpoints
│   │   └── interactions.py   # HCP & interaction CRUD endpoints
│   ├── main.py               # FastAPI server
│   ├── seed.py               # Database seeder
│   └── requirements.txt      # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── api/
│   │   │   └── apiClient.js  # Axios API clients
│   │   ├── components/
│   │   │   ├── ChatInterface.jsx        # Conversational AI Assistant
│   │   │   ├── HCPSidebar.jsx           # HCP search list
│   │   │   ├── InteractionHistory.jsx   # Right list panel
│   │   │   └── LogInteractionForm.jsx   # Structured entry form
│   │   ├── store/
│   │   │   ├── crmSlice.js   # Redux state slice & async thunks
│   │   │   └── store.js      # Configure Redux Store
│   │   ├── App.jsx           # Grid-based main dashboard
│   │   ├── index.css         # Modern dark CSS tokens & styling
│   │   └── main.jsx          # Entrypoint wrapping Redux Provider
│   ├── package.json          # React dependencies
│   └── index.html
└── README.md
```

---

## ⚡ How to Run

### Step 1: Clone and Set Up the Backend
1. Navigate to the backend directory:
   ```bash
   cd backend
   ```
2. Create and activate a Python virtual environment:
   ```bash
   python -m venv .venv
   # Windows:
   .venv\Scripts\activate
   # macOS/Linux:
   source .venv/bin/activate
   ```
3. Install the dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Create a `.env` file from the example:
   ```bash
   cp .env.example .env
   ```
5. Open `.env` and fill in your **Groq API Key**:
   ```env
   GROQ_API_KEY=gsk_your_groq_api_key_here
   ```
6. Start the FastAPI server (it automatically seeds sample data on launch):
   ```bash
   python main.py
   ```
   *Note: If no PostgreSQL configuration is found, the server automatically initializes a local SQLite file `crm_hcp.db`.*

### Step 2: Set Up the Frontend
1. Open a new terminal and navigate to the frontend directory:
   ```bash
   cd frontend
   ```
2. Install npm dependencies:
   ```bash
   npm install
   ```
3. Start the Vite React development server:
   ```bash
   npm run dev
   ```
4. Open your browser and navigate to `http://localhost:5173`.

---

## 📊 Database Schema

```sql
-- HCPs Table
CREATE TABLE hcps (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name VARCHAR(255) NOT NULL,
  specialization VARCHAR(100),
  hospital VARCHAR(255),
  city VARCHAR(100),
  email VARCHAR(255),
  phone VARCHAR(50),
  npi_number VARCHAR(20),
  prescribing_level VARCHAR(20) DEFAULT 'medium',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Interactions Table
CREATE TABLE interactions (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  hcp_id INTEGER REFERENCES hcps(id) ON DELETE CASCADE,
  rep_name VARCHAR(255) DEFAULT 'Field Rep',
  interaction_type VARCHAR(50) DEFAULT 'in_person',
  products_discussed TEXT DEFAULT '[]', -- Stored as JSON string
  discussion_summary TEXT,
  sentiment VARCHAR(20) DEFAULT 'neutral',
  concerns_raised TEXT,
  samples_provided TEXT DEFAULT '[]', -- Stored as JSON string
  follow_up_date DATE,
  follow_up_notes TEXT,
  raw_notes TEXT,
  location VARCHAR(255),
  duration_minutes INTEGER,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP
);

-- Products Table
CREATE TABLE products (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name VARCHAR(255) NOT NULL,
  category VARCHAR(100),
  description TEXT,
  indication TEXT
);
```
