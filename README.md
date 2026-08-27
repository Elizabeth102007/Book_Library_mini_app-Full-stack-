Here is a restructured, production-ready `README.md` that strictly separates system installation, backend configuration, and frontend usage into clear, standalone sections.

```markdown
#  Library Management System 

A full-stack web application for managing a library catalogue featuring a FastAPI + SQLModel REST API and a vanilla HTML/CSS/JS client interface.

---

##  Repository Structure

```text
.
├── library_api/          # Backend service directory
│   ├── database.py       # Engine creation & session handling
│   ├── models.py         # Database models & data schemas
│   └── main.py           # API routes, middleware & auth security
│
└── library_frontend/     # Frontend client directory
    ├── index.html        # Client structure
    ├── style.css         # Styling rules
    └── app.js            # Dynamic DOM logic & HTTP fetch handlers

```

---

##  Prerequisites

Before getting started, ensure you have the following installed on your machine:

* **Python**: Version 3.10 or higher
* **Web Browser**: Any modern browser (Chrome, Firefox, Edge, Safari)
* **Database Engine**: SQLite (included with Python) or PostgreSQL

---

##  System Installation & Environment Setup

Follow these steps to clone the repository and prepare your environment:

### 1. Clone the Repository

```bash
git clone https://github.com/Elizabeth102007/Book_Library_mini_app-Full-stack-.git
cd library-system

```

### 2. Create a Python Virtual Environment

```bash
# macOS / Linux
python3 -m venv venv
source venv/bin/activate

# Windows (Command Prompt / PowerShell)
python -m venv venv
.\venv\Scripts\activate

```

### 3. Install Dependencies

```bash
pip install fastapi sqlmodel uvicorn python-dotenv

```

---

##  Backend Configuration & Operation

The backend handles database persistence, ISBN uniqueness checks, data validation, and API authentication.

### 1. Configure Environment Variables

Create a `.env` file directly inside the `library_api/` directory:

```env
DATABASE_URL=sqlite:///./library.db
BOOK_API_KEY=your-secret-api-key

```

> **Database Configuration Note:**
> To use PostgreSQL instead, update `DATABASE_URL` to match your connection string format:
> `postgresql://username:password@localhost:5432/library_db`

### 2. Start the Backend Server

Navigate into the `library_api` directory and run the application using Uvicorn:

```bash
cd library_api
uvicorn main:app --reload --host 127.0.0.1 --port 8000

```

* **Database Initialization:** Database tables are created automatically on application startup via the FastAPI lifespan context manager.
* **Interactive Documentation:** Once running, view interactive OpenAPI docs at `http://127.0.0.1:8000/docs`.

### 3. Backend API Reference

All requests require an `X-API-Key` HTTP header matching your configured `.env` key.

| Method | Endpoint | Query Parameters / Body | Description |
| --- | --- | --- | --- |
| `POST` | `/books` | JSON Body (`BookCreate`) | Create a new book record |
| `GET` | `/books` | `author`, `genre`, `available`, `offset`, `limit` | Fetch all books with optional filtering |
| `GET` | `/books/{id}` | None | Fetch single book by primary key ID |
| `PUT` | `/books/{id}` | JSON Body (`BookCreate`) | Full update/replacement of a book record |
| `PATCH` | `/books/{id}` | JSON Body (`BookUpdate`) | Partial update of specific book fields |
| `DELETE` | `/books/{id}` | None | Remove a book record by ID |

---

##  Frontend Usage & Logic

The frontend is a lightweight SPA (Single Page Application) built with zero external framework dependencies.

PS: The frontend was generated with artificial intelligence

### 1. Launching the Interface

1. Ensure the backend server is active at `http://127.0.0.1:8000`.
2. Open `library_frontend/index.html` directly in your web browser, or serve it using an extension like VS Code's **Live Server**.

### 2. How the Client Operates

* **Authentication Handling:**
Enter your API Key into the **Authentication** input card. The JavaScript client injects this key into the `X-API-Key` HTTP header for every subsequent HTTP fetch request (`GET`, `POST`, `PUT`, `DELETE`).
* **Fetching & Filtering Books (`GET`):**
Clicking **Apply Filters** extracts form values for Author, Genre, and Availability, formats them into URL query parameters via `URLSearchParams`, and refreshes the display grid.
* **Creating & Editing Books (`POST` / `PUT`):**
* Form state is managed dynamically via a hidden `#book-id` input field.
* Submitting an empty form calls `POST /books`.
* Clicking **Edit** on a book card populates the form with existing record values and switches mode to `PUT /books/{id}`.


* **Error Handling & Feedback:**
Non-2xx HTTP responses trigger a formatted modal alert parsing Pydantic validation errors (422) or server detail errors (e.g., 401 Unauthorized, 409 Duplicate ISBN).

```

```
