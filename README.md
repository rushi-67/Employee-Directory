# Employee Directory

A Django employee directory with server-rendered pages and a JSON API. The app supports employee records, departments, name/email search, department and status filters, pagination, employee details, activation/deactivation, and CRUD operations.

## Requirements

- Python 3.10 or newer
- Django 6.1 (the project was created with Django 6.1)

## Setup (Windows PowerShell)

From the repository folder:

```powershell
.\venv\Scripts\Activate.ps1
cd config
python manage.py migrate
python manage.py runserver
```

Open <http://127.0.0.1:8000/>. The included migration preserves existing employees and maps their department codes to department records. For employees already in the database, the migration uses the migration date as their joining date; edit those dates from the employee form if you know the correct dates.

To manage departments in the admin site, create a superuser and sign in:

```powershell
python manage.py createsuperuser
```

Visit <http://127.0.0.1:8000/admin/>. The migration seeds Engineering (ENG), Human Resources (HR), Finance (FIN), Operations (OPS), and Marketing (MKT). Add or edit departments there.

## Data model

- **Department**: unique `code` and `name`.
- **Employee**: first and last name, unique email, optional phone, job title (`role`), department foreign key, joining date, salary, and active status.
- A department cannot be deleted while it has employees (`PROTECT`).

## Web pages

| Page | URL | Purpose |
| --- | --- | --- |
| Directory | `/` | Search by name/email; filter by department/status; paginate results |
| Add employee | `/employee/add/` | Create a validated employee record |
| Employee details | `/employee/<id>/` | View, edit, deactivate/reactivate, or delete a record |
| Edit employee | `/employee/<id>/edit/` | Update employee details |
| Delete employee | `/employee/<id>/delete/` | Confirm and delete an employee |

## JSON API

The API accepts and returns JSON. The `department` value on employee writes is the department's numeric database `id` (get IDs from `/api/departments/`). Dates use `YYYY-MM-DD`. Salary is returned as a string to preserve decimal precision. These demo endpoints do not require authentication; add authentication and authorization before exposing them beyond a local/trusted environment.

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/api/departments/` | List departments |
| GET | `/api/employees/` | List employees; accepts `q`, `department` (department code), `status` (`active`/`inactive`), `page` |
| POST | `/api/employees/` | Create employee |
| GET | `/api/employees/<id>/` | Retrieve one employee |
| PUT | `/api/employees/<id>/` | Replace employee fields (all required fields must be sent) |
| PATCH | `/api/employees/<id>/` | Update supplied fields |
| DELETE | `/api/employees/<id>/` | Delete employee |

Employee JSON fields:

```json
{
  "first_name": "Jane",
  "last_name": "Doe",
  "email": "jane@example.com",
  "phone": "+91 9876543210",
  "role": "Software Engineer",
  "department": 1,
  "joining_date": "2025-01-15",
  "salary": "75000.00",
  "is_active": true
}
```

Examples (PowerShell):

```powershell
curl.exe http://127.0.0.1:8000/api/departments/
curl.exe "http://127.0.0.1:8000/api/employees/?q=jane&status=active&page=1"
curl.exe -X POST http://127.0.0.1:8000/api/employees/ -H "Content-Type: application/json" -d '{"first_name":"Jane","last_name":"Doe","email":"jane@example.com","phone":"+91 9876543210","role":"Software Engineer","department":1,"joining_date":"2025-01-15","salary":"75000.00","is_active":true}'
```

Invalid or duplicate values return HTTP 400 with field-level validation messages. A missing employee returns HTTP 404. List responses contain `count`, `page`, `pages`, and `results`.

## Database migration

The existing choice-based department field is migrated to a related Department table while retaining employee records. Apply schema updates with:

```powershell
python manage.py migrate
```

For local development, SQLite data is stored at `config/db.sqlite3`. Back it up before manual schema changes.

## Checks

```powershell
python manage.py check
python manage.py test
```