# Project Overview

Our project is a **Return & Exchange Management API** for e-commerce websites.

The idea is to provide an API that can be connected to an e-commerce website to manage return and exchange requests. Instead of handling everything inside the website itself, the API handles the return process and stores the request information in a database.

The system allows us to:

- Create return and exchange requests
- View all requests
- View a specific request
- Check if a request is eligible for return
- Update the request status
- Manage the return policy
- Generate simple reports about the requests

Each request contains information such as the order ID, product code, request type, reason, purchase date, status, and creation date.

We are using **FastAPI** for the API, **SQLAlchemy** to communicate with the database, and **SQLite** to store the data.

# How We Developed the Project

We used an **Agile iterative approach** during development.

Instead of building the whole project and testing everything at the end, we divided the project into smaller parts and worked on them separately.

For example, the database part was completed and tested first. After that, we connected it to the API and tested the connection again to make sure that data was actually being saved and retrieved correctly.

We followed the same idea with the other parts of the project. Each teammate worked on their assigned part, tested it, and then we integrated it with the rest of the system.

Our basic workflow was:

**Build → Test → Connect → Test Again**

We also used GitHub to manage the project. Each teammate worked on their own branch, pushed their changes, and then the changes were reviewed and merged into the main branch.

This helped us catch problems while developing each part instead of waiting until the whole project was finished.

## Run the API

Install the requirements and start the application from the repository root:

```bash
python -m pip install -r requirements.txt
uvicorn src.main:app --reload
```

Swagger UI is available at `http://127.0.0.1:8000/docs`.

The API supports creating and retrieving requests, updating request status,
checking eligibility, managing the return policy, and viewing reports. Set a
return policy with `PUT /policy` before checking eligibility or approving a
request.

Run the test suite from the repository root with:

```bash
python -m unittest discover -v
```