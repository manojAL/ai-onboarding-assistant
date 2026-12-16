# AI Onboarding Assistant — Project Documentation

## 1. Processes Involved and How Each Process Works

### 1.1 Document Ingestion, Chunking, and Vector Indexing (RAG Setup)

- **Document Loading (`backend/rag/loader.py`):** Scans the `backend/docs/` directory for `.txt` onboarding documents (such as the Employee Handbook, Benefits & Insurance Guide, IT Setup Guide, Security & Password Policy, Payroll FAQ, Leave & Attendance Policy, 30-60-90 Plan, Company Values, Communication Guidelines, and Team Directory) and reads each file using UTF-8 encoding.
- **Text Chunking (`backend/rag/chunker.py`):** Splits each document into overlapping character windows using a sliding window (`CHUNK_SIZE = 500` characters, `CHUNK_OVERLAP = 50` characters) so context is preserved across chunk boundaries.
- **Embedding Generation (`backend/rag/embedder.py`):** Loads the `BAAI/bge-small-en-v1.5` SentenceTransformer model once (singleton pattern) and converts each chunk into a dense vector embedding.
- **Persistent Vector Storage (`backend/rag/vector_store.py`):** Stores all chunk embeddings, raw text, and source filename metadata in a persistent ChromaDB collection (`onboarding_docs`) saved on disk under `backend/chroma_db/`. On startup/first query, if the collection already exists and is non-empty, it is reused directly instead of rebuilding.

### 1.2 Semantic Context Retrieval

- When a user submits a message, `retrieve_context()` prefixes the query with `"Represent this sentence for searching relevant passages: "` (as expected by BGE embedding models) and encodes it into a query vector.
- ChromaDB performs similarity search against the `onboarding_docs` collection and returns the top `TOP_K = 3` most relevant document chunks along with their `source` filenames.

### 1.3 Multi-Turn Conversation Memory & Prompt Construction

- **History Retrieval (`backend/database/models.py`):** Before processing a new message, `get_recent_chat_history()` fetches up to `MAX_HISTORY_MESSAGES = 8` recent text turns for that session in chronological order so follow-up turns (such as providing missing details for a meeting) retain context.
- **Prompt Assembly (`backend/llm/prompt_builder.py`):** `build_messages()` builds a structured chat payload:
  1. A **system message** containing assistant role instructions, clean Markdown formatting rules (headings, concise bullet lists, no raw HTML tags), and the 3 retrieved `[Source: ...]` document chunks.
  2. The **conversation history** (`user` and `assistant` turns).
  3. The **latest user message**.

### 1.4 LLM Inference & Tool Calling

- **Groq API Integration (`backend/llm/groq_client.py`):** `ask_llm()` sends the assembled `messages` list and 10 JSON function-calling schemas (`TOOLS` from `backend/tasks/tool_definitions.py`) to Groq using the `openai/gpt-oss-20b` model.
- **Two Output Modes:**
  - **Plain-Text Answer:** If the user asked an informational question (or if required tool arguments are still missing), the model responds with a Markdown-formatted text reply.
  - **Tool Call:** If the user requested an action or live lookup and provided the required parameters, the model returns a structured tool call (`name` + JSON `arguments`).
- **Fallback Recovery:** If Groq raises a `BadRequestError` due to a malformed tool call, `ask_llm()` automatically retries once without `tools` so the user still receives a helpful text response instead of an HTTP 500 failure.

### 1.5 Task Building, Read-Only Execution, and Human-in-the-Loop Confirmation

- **Task Transformation (`backend/tasks/executor.py`):** `build_task_from_tool_call()` maps raw tool arguments into a UI-ready `Task` object (`type`, `title`, `fields` with human-readable labels, and `status` or `readOnly`).
- **Read-Only Tasks (`run_readonly_task` in `backend/tasks/handlers.py`):** For `get_weather`, `check_holiday_calendar`, and `check_task_status`, the backend runs the lookup immediately without waiting for user confirmation and appends a `Result` field to the card:
  - `get_weather` (`tasks/integrations/weather.py`): Calls the OpenWeatherMap API (`units=metric`) and returns weather description and temperature.
  - `check_holiday_calendar` (`tasks/integrations/holiday.py`): Calls the Nager.Date Public Holidays API (`date.nager.at`) and returns up to 5 upcoming public holidays for the requested region.
  - `check_task_status`: Returns a status placeholder message.
- **Action Tasks (`execute_task` in `backend/tasks/handlers.py`):** For state-changing actions (`schedule_meeting`, `log_task`, `request_leave`, `set_reminder`, `submit_it_request`, `book_onboarding_session`, `escalate_issue`), the task is saved with `status = "pending"`. It only executes when the user clicks **Confirm** in the UI (`POST /api/tasks/confirm`), which updates the task status to `confirmed`, executes the handler, and saves a confirmation message in the chat. Clicking **Cancel** (`POST /api/tasks/cancel`) marks the task `cancelled` without executing it.

### 1.6 Input Validation & Sliding-Window Rate Limiting

- **Input Validation (`backend/validators.py`):**
  - Enforces valid JSON object payloads on write endpoints.
  - Validates UUID formatting for `session_id` and `message_id`.
  - Trims user input, blocks empty/whitespace-only messages, rejects unsupported control characters, enforces `MAX_MESSAGE_LENGTH = 2000` characters and `MAX_SESSION_TITLE_LENGTH = 80` characters, and returns structured `400 VALIDATION_ERROR` JSON responses.
  - Guards task confirmation/cancellation against missing tasks (`404`), read-only tasks (`400`), and duplicate confirm/cancel attempts on non-pending tasks (`409`).
- **Rate Limiting (`backend/rate_limiter.py`):**
  - Implements a thread-safe in-memory sliding-window rate limiter (`SlidingWindowRateLimiter`) keyed by endpoint bucket and client IP (`X-Forwarded-For` or `remote_addr`).
  - Configured limits per 60-second window: `15` requests for `/api/chat`, `10` for session creation/deletion, `20` for task confirm/cancel, and `60` for `GET /api/sessions`.
  - Attaches `X-RateLimit-Limit`, `X-RateLimit-Remaining`, and `X-RateLimit-Reset` headers to valid responses, and returns HTTP `429 RATE_LIMIT_EXCEEDED` with a `Retry-After` header when exceeded.
- **Frontend Enforcement (`InputBar.tsx`, `api.ts`, `App.tsx`):** Mirrors empty/length validation locally with a character counter, disables duplicate submissions while a request is in flight, parses API errors cleanly via `ApiError`, and displays a live countdown timer during `429` rate-limit cooldowns.

### 1.7 SQLite Persistence, Auto-Titling, and Source Citations

- **Database Schema & Migration (`backend/database/db.py`):** Stores `sessions`, `messages`, and `tasks` in `backend/database/onboarding.db`, and automatically migrates older databases to add the `sources_json` column on `messages`.
- **Auto-Titling & Session Cleanup (`backend/database/models.py`):** Automatically updates a session's title from `"New chat"` to a truncated version of the first user prompt (up to 44 characters), stores referenced RAG document filenames in `sources_json` (skipping clarification/unknown/tool replies), and supports full cascading session deletion (`DELETE /api/sessions/<session_id>`).

### 1.8 Frontend Rendering & Interactive UI

- **Markdown Rendering (`MarkdownContent.tsx`, `TextBubble.tsx`):** Parses assistant responses into formatted headings, paragraphs, bold/italic text, code blocks, lists, `<br>` line breaks, and scrollable styled tables, alongside source citation badges and a one-click copy button.
- **Empty-State & Feedback (`ChatWindow.tsx`, `Sidebar.tsx`):** Displays clickable starter prompts on new chats, an animated `"Thinking…"` indicator during API calls, and hover-to-delete session controls in the sidebar.
- ## **2. Tech Stack Used and For What**

| Layer | Technology | Purpose in Project |
|---|---|---|
| **Frontend Framework** | React 19 + TypeScript | Component-based chat UI, strict static typing (`Session`, `Message`, `Task`) |
| **Build Tool & Dev Server** | Vite 8 + `@vitejs/plugin-react` | Fast local development server (port `5173`) and production TypeScript/bundle build |
| **Styling & Icons** | Tailwind CSS 3 + PostCSS + Autoprefixer + `lucide-react` | Responsive layout, chat bubbles, task cards, markdown tables, and UI icons |
| **Backend Web Framework** | Python + Flask + `flask-cors` | REST API server (port `5000`), JSON routing, error handling, CORS for frontend |
| **Configuration & Env** | `python-dotenv` | Loads `GROQ_API_KEY` and `OPENWEATHER_API_KEY` from `backend/.env` |
| **LLM Inference** | Groq SDK (`groq`) using `openai/gpt-oss-20b` | Natural-language answer generation and structured function/tool calling |
| **Embeddings** | `sentence-transformers` (`BAAI/bge-small-en-v1.5`) | Generates semantic vector embeddings for onboarding docs and user queries |
| **Vector Database** | ChromaDB (`chromadb`) | Persistent local vector store (`backend/chroma_db/`) for top-k RAG retrieval |
| **Relational Database** | SQLite (`sqlite3`) | Stores chat sessions, message history, source citations, and task states (`onboarding.db`) |
| **External Integrations** | `requests` + OpenWeatherMap API + Nager.Date API | Real-time weather lookups and public holiday calendar lookups |
| **Security & Reliability** | Custom `validators.py` + `rate_limiter.py` | Payload validation, UUID/length checks, sliding-window IP rate limiting (`429`) |

---

## **3. Detailed Workflow**

1. **Application Startup:**
   - The Flask backend loads `.env` variables, initializes/migrates the SQLite schema (`init_db()`), enables CORS, and listens on `http://localhost:5000`.
   - The Vite/React frontend starts on `http://localhost:5173`, fetches existing sessions via `GET /api/sessions` (creating a new session via `POST /api/sessions` if none exist), and renders the sidebar and active chat window.

2. **User Submits a Prompt:**
   - The user types a message in `InputBar` (or clicks a quick-start card in `ChatWindow`).
   - Frontend validation verifies the message is non-empty and within `2000` characters, blocks duplicate sends (`isSending = true`), optimistically renders the user bubble, and sends `POST /api/chat` with `{ session_id, text }`.

3. **Backend Gatekeeping (Rate Limit + Validation):**
   - `@rate_limit("chat")` checks the client IP against the `15 requests / 60s` sliding window. If exceeded, it immediately returns HTTP `429` with `Retry-After`.
   - `validate_chat_payload()` validates the JSON structure, `session_id` UUID format, non-empty `text`, character limit, and control characters, returning `400` on invalid input or `404` if the session does not exist.

4. **Context & Persistence Preparation:**
   - The backend loads up to `8` prior messages (`get_recent_chat_history()`), saves the new user message to SQLite, and auto-titles the session if its title is still `"New chat"`.

5. **RAG Retrieval:**
   - `retrieve_context()` embeds the user's text via `BAAI/bge-small-en-v1.5` and queries ChromaDB for the top `3` matching document chunks and their filenames.

6. **LLM Decision (Answer vs. Tool Call):**
   - `build_messages()` combines the system instructions, retrieved chunks, conversation history, and current question.
   - `ask_llm()` calls Groq with the 10 tool schemas.

7. **Response Branching:**
   - **Branch A — Informational / Clarification Reply (`type == "text"`):** The backend attaches unique source filenames (unless the reply is an "I don't know" or missing-details prompt), saves the message to SQLite, and returns it. The frontend renders formatted Markdown + source citation pills.
   - **Branch B — Read-Only Tool Call (`get_weather`, `check_holiday_calendar`, `check_task_status`):** The backend executes `run_readonly_task()` immediately, appends the `Result` field, saves the message + task (`readOnly = True`), and the frontend renders a read-only `TaskCard`.
   - **Branch C — Action Tool Call (`schedule_meeting`, `request_leave`, etc.):** The backend builds a `pending` task card, saves it in SQLite, and returns it. The frontend renders a `TaskCard` with **Confirm** and **Cancel** buttons.

8. **Task Confirmation / Cancellation:**
   - Clicking **Confirm** triggers `POST /api/tasks/confirm`. The backend validates `message_id`, verifies the task is `pending` (preventing duplicate execution via `409`), marks it `confirmed`, runs `execute_task()`, and saves + returns a new assistant confirmation message.
   - Clicking **Cancel** triggers `POST /api/tasks/cancel`, marking the task `cancelled` in SQLite and updating the UI badge.

---

## **4. Detailed Complete Project Description**

The **AI Onboarding Assistant** is a full-stack, Retrieval-Augmented Generation (RAG) and tool-calling web application built to help newly hired employees navigate company policies and complete common onboarding tasks through a single conversational interface.

Instead of forcing new hires to manually search across scattered HR, IT, payroll, benefits, and security documents—or switch between multiple tools to schedule orientations, request leave, raise IT tickets, or check holidays—the assistant combines **local semantic document search** with **LLM-driven task automation**:

- **Grounded Policy Q&A:** Ten onboarding knowledge-base documents stored in `backend/docs/` are chunked, embedded locally using `BAAI/bge-small-en-v1.5`, and indexed in a persistent ChromaDB vector store. When a user asks a policy question, only the most relevant excerpts are injected into the prompt, and the assistant cites the referenced document files directly beneath its formatted response.
- **Human-in-the-Loop Task Execution:** The assistant exposes 10 structured tools to the Groq-hosted LLM (`openai/gpt-oss-20b`). Read-only queries (live weather via OpenWeatherMap, public holidays via Nager.Date, task status) execute immediately, while state-changing actions (scheduling meetings, logging tasks, requesting leave, setting reminders, submitting IT requests, booking orientation sessions, escalating urgent issues) generate an interactive preview card requiring explicit **Confirm** or **Cancel** approval before execution.
- **Multi-Turn Context & Session Management:** Conversations are persisted in SQLite (`sessions`, `messages`, `tasks`), auto-titled from the user's first message, and fed back as recent conversation history so multi-turn interactions (such as filling in missing meeting details across messages) work naturally.
- **Production-Oriented Safeguards:** Both backend and frontend enforce strict input validation (UUID checks, character limits, control-character filtering, duplicate task-action protection) and per-IP sliding-window rate limiting with `Retry-After` cooldown feedback in the UI.

---

## **5. Detailed Chain of User Operations**

1. **Launch & Initial Load:**
   - User opens the web app (`http://localhost:5173`).
   - The app loads saved chat sessions into the left sidebar (or automatically creates a fresh `"New chat"` session) and displays the Welcome screen with 4 quick-start prompt cards.

2. **Starting a Query (Quick Prompt or Custom Input):**
   - User either clicks a quick-start card (e.g., *Security & Password Policy*) or types a question into the auto-resizing input box and presses **Enter** (using **Shift+Enter** for multi-line text).
   - If the input is empty or exceeds `2,000` characters, an inline validation message prevents submission and displays a character counter.

3. **Viewing Formatted RAG Responses & Citations:**
   - While waiting, a `"Thinking…"` indicator appears.
   - Once received, the assistant bubble displays structured Markdown (headings, bold labels, lists, or tables), source document badges (e.g., `Security Password Policy`) at the bottom, and a **Copy** icon on hover.
   - The sidebar and header automatically rename `"New chat"` to match the user's opening question.

4. **Multi-Turn Action Request & Confirmation:**
   - User requests an action, either in one message (*"Schedule a meeting called 'Onboarding Sync' on 2026-12-18 at 11:00 AM"*) or across turns (e.g., typing *"I want to book a meeting"*, then answering the assistant's follow-up prompt with Title, Date, and Time).
   - The assistant renders a structured **Task Card** showing all extracted fields and **Confirm** / **Cancel** buttons.
   - User clicks **Confirm** -> card status updates to **Confirmed**, and a follow-up assistant message confirms execution (or user clicks **Cancel** -> status updates to **Cancelled**).

5. **Running Read-Only Live Lookups:**
   - User asks *"What's the weather in Bengaluru?"* or *"Check the public holidays for December in US."*
   - The assistant renders a read-only **Task Card** containing the live API result immediately with no confirmation step required.

6. **Handling Rate Limits & Validation Errors:**
   - If the user sends more than `15` chat messages within `60` seconds, the backend returns HTTP `429`, and the input bar displays a live countdown banner (*"Rate limit reached. You can send another message in Xs"*) while temporarily disabling the send button until the cooldown finishes.

7. **Managing Multiple Chats:**
   - User clicks **New chat** in the sidebar to start a separate topic, switches between past chats in the history list (reloading persisted messages, tasks, and sources from SQLite), or hovers over a chat and clicks the **Trash** icon to permanently delete that session.
## **Sample Prompts**

### **1. Questions from Onboarding Docs (RAG)**

These pull answers from your files in `c:\Users\manoj\Desktop\ai-onboarding-assistant\backend\docs`:

- *"What are the company's password and security requirements?"* (from security_password_policy.txt)
- *"What should I focus on in my first 30, 60, and 90 days?"* (from onboarding_30_60_90_plan.txt)
- *"How does health insurance and benefits enrollment work?"* (from benefits_insurance_guide.txt)
- *"When is payroll processed and how do I check compensation details?"* (from payroll_compensation_faq.txt)
- *"How do I set up my laptop and accounts for IT?"* (from it_setup_guide.txt)
- *"Who is in the engineering leadership team?"* (from team_directory_org_chart.txt)

### **2. Action Tasks (Show a Confirm / Cancel Card)**

These trigger tool calls that wait for you to click **Confirm** or **Cancel**:

- **Schedule meeting:** *"Schedule a meeting called 'Onboarding Sync' on 2026-12-18 at 11:00 AM with Priya for 30 minutes."*
- **Request leave:** *"Request casual leave from 2026-12-24 to 2026-12-26 for family travel."*
- **Submit IT request:** *"Submit an IT request for software access to GitHub and Jira."*
- **Book onboarding session:** *"Book an HR orientation session for 2026-12-17 at 2:00 PM."*
- **Set reminder:** *"Remind me to submit my tax forms on 2026-12-20 at 10:00 AM."*
- **Log task:** *"Log my task 'Laptop setup' as completed today."*
- **Escalate issue:** *"Escalate a high-urgency issue: my corporate email account is still locked."*

### **3. Read-Only Lookups (Run Immediately)**

These return results directly without a Confirm button:

- **Weather:** *"What's the weather in Bengaluru?"*
- **Holiday calendar:** *"Check the public holidays for December in IN."* (or `US`)
- **Task status:** *"Check the status of my Laptop setup task."
### **5. Grounding / Out-of-Scope Guard**

Verify it doesn't hallucinate answers outside `backend/docs`:

- `What is the Wi-Fi password for the Tokyo office guest network?` → *Expected:* Says it doesn't know / not in the provided docs.

---

### **6. Input Validation Tests**

- **Empty / Whitespace:** Press `Space` a few times and try clicking Send → Send button stays disabled (and pressing Enter shows `"Please enter a message before sending."`).
- **Character Limit (`2000` chars):** Paste ~`1600+` characters to see the counter appear; paste `2001+` characters to verify the red counter (`2001 / 2000`), red border, and disabled Send button.
- **API-level Validation (PowerShell check):**

  ```powershell
  Invoke-RestMethod -Uri "http://localhost:5000/api/chat" -Method Post -ContentType "application/json" -Body '{"session_id":"bad-id","text":"hi"}'
  ```

  → *Expected:* HTTP `400` (`VALIDATION_ERROR`).

---

### **7. Rate Limiting Test (`15` chat messages per `60s`)**

- Send `15` short messages rapidly in the chat (e.g., `hi 1`, `hi 2`, ... `hi 15`), then send a **16th** message within 60 seconds:
  - *Expected:* HTTP `429` from backend, optimistic user bubble is rolled back, and an amber banner shows *"Rate limit reached. You can send another message in Xs"* with a live countdown until it unlocks.
