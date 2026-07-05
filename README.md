# CSV Import Service

## Project Overview

This project is an asynchronous CSV Import Service built using FastAPI, Celery, Redis, and PostgreSQL.

The application allows users to upload employee CSV files, processes them asynchronously using Celery, stores employee data in PostgreSQL, and provides APIs to check upload status and retrieve imported employee records.


## Features

- Upload employee CSV files
- Validate CSV file format
- Asynchronous CSV processing using Celery
- Redis as the message broker
- Store employee records in PostgreSQL
- Track upload status
- Retrieve uploaded employee records



## Technologies Used

- Python 3
- FastAPI
- PostgreSQL
- SQLAlchemy
- Celery
- Redis (Memurai on Windows)
- Uvicorn



## Project Structure

```
csv_import_service
│
├── app
│   ├── celery_app.py
│   ├── config.py
│   ├── database.py
│   ├── main.py
│   ├── models.py
│   ├── routes.py
│   ├── schemas.py
│   ├── tasks.py
│   ├── utils.py
│   └── worker.py
│
├── uploads
├── requirements.txt
└── README.md
```


## Installation

### Create Virtual Environment

```bash
python -m venv .venv
```

### Activate Virtual Environment

Windows

```bash
.venv\Scripts\activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```



## Configure PostgreSQL

Create a database named:

```
csv_import
```

Update database settings in `app/config.py` if required.

---

## Start Redis (Memurai)

Make sure Memurai is running on:

```
localhost:6379
```

---

## Run FastAPI

```bash
uvicorn app.main:app --reload
```

---

## Run Celery Worker

```bash
celery -A app.worker worker --pool=solo --loglevel=info
```

---

## API Endpoints

### Upload CSV

**POST**

```
/uploads
```

### Get Upload Status

**GET**

```
/uploads/{upload_id}
```

### Get Employees

**GET**

```
/uploads/{upload_id}/employees
```

---

## Sample CSV Format

```csv
employee_id,name,email,department,salary
EMP001,Rahul Sharma,rahul@example.com,IT,55000
EMP002,Priya Verma,priya@example.com,HR,48000
```

---

## Author

Neha Joshi