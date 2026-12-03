# Return & Exchange Management API

## 1. Project Overview

Our project is a **Return & Exchange Management API** for e-commerce websites.

The API manages return and exchange requests, stores their information, checks return eligibility, manages request statuses, handles the return policy, and generates basic reports.

We use **FastAPI** for the API, **SQLAlchemy** for database interaction, and **SQLite** for data storage.

## 2. Main Features

- Create return and exchange requests
- View all requests
- View a specific request
- Check return eligibility
- Manage request status
- Manage the return policy
- Generate basic reports

Each request contains the order ID, product code, request type, reason, purchase date, status, and creation date.

## 3. System Structure

```text
E-commerce Client
       ↓
    FastAPI
       ↓
 Business Logic
       ↓
 Database Layer
       ↓
    SQLite
```

Each part has a separate responsibility, which makes the system easier to test and integrate.

## 4. Development Approach

We followed an **Agile iterative and incremental approach**.

We divided the project into smaller parts and tested each part after completing it before connecting it to the other components.

Our basic workflow was:

**Build → Test → Connect → Test Again**

For example, we developed and tested the database layer first, then connected it to the API and tested the complete flow.

## 5. Team Responsibilities

- **API & Integration:** FastAPI endpoints and connecting the different components.
- **Database:** SQLite, SQLAlchemy models, and CRUD operations.
- **Business Logic:** Return eligibility and status transition rules.
- **Reports:** Request statistics and reports.

## 6. Testing

Run the automated tests from the repository root:

```bash
python -m unittest discover -v
```

The tests cover the database functions, eligibility and status rules, report
calculations, and API/database integration using an in-memory SQLite database.

## 7. GitHub Workflow

We used GitHub for version control.

Each team member worked on a separate branch, tested their changes, pushed the branch, and created a Pull Request before merging into `main`.

```text
Feature Branch
      ↓
   Testing
      ↓
 Pull Request
      ↓
   Review
      ↓
    main
```

## 8. Running the API

From the repository root, install the requirements and start the application:

```bash
python -m pip install -r requirements.txt
uvicorn src.main:app --reload
```

Swagger UI is available at `http://127.0.0.1:8000/docs`. Configure the return
window with `PUT /policy` before checking eligibility or approving a request.

The API routes are:

- `GET /` and `GET /health`
- `POST /returns`, `GET /returns`, and `GET /returns/{id}`
- `PATCH /returns/{id}/status`
- `GET /returns/{id}/eligibility`
- `GET /policy` and `PUT /policy`
- `GET /reports`