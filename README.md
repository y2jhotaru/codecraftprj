# CodeCraftHub

CodeCraftHub is a beginner-friendly Flask project for learning REST API fundamentals.
It helps developers track courses they want to study and stores data in a simple JSON file instead of a database.

This project is designed for first-time API learners, so the code focuses on:
- clear CRUD endpoints
- readable validation logic
- simple file-based persistence

## 1. Project Overview

In CodeCraftHub, each course includes:
- `id` (auto-generated integer starting at 1)
- `name` (required)
- `description` (required)
- `target_date` (required, `YYYY-MM-DD`)
- `status` (required: `Not Started`, `In Progress`, `Completed`)
- `created_at` (auto-generated timestamp)

The API supports full CRUD operations:
- Create a course
- Read all courses or one course
- Update a course
- Delete a course

## 2. Features

- Built with Flask (lightweight Python web framework)
- Full REST API CRUD operations
- JSON file storage (`courses.json`) with no database setup
- Auto-creates `courses.json` if it does not exist
- Input validation for required fields, status values, and date format
- Beginner-friendly error messages for common mistakes
- Clean and simple code structure for learning

## 3. Installation (Step-by-Step)

### Prerequisites

- Python 3.10+ installed
- Terminal (PowerShell, CMD, or Bash)

### Steps

1. Open a terminal in the project folder.
2. Create a virtual environment:

```bash
python -m venv .venv
```

3. Activate the virtual environment.

Windows (PowerShell):

```powershell
.venv\Scripts\Activate.ps1
```

Windows (CMD):

```cmd
.venv\Scripts\activate.bat
```

macOS/Linux:

```bash
source .venv/bin/activate
```

4. Install dependencies:

```bash
pip install -r requirements.txt
```

## 4. How to Run the Application

Start the Flask server:

```bash
python app.py
```

You should see output showing Flask is running.

Base URL:

```text
http://127.0.0.1:5000
```

## 5. API Endpoints Documentation

All endpoints are under `/api/courses`.

### A. Create Course

- Method: `POST`
- URL: `/api/courses`

Request body:

```json
{
  "name": "Flask Fundamentals",
  "description": "Learn routing, request handling, and responses",
  "target_date": "2026-06-10",
  "status": "Not Started"
}
```

Example command:

```bash
curl -X POST http://127.0.0.1:5000/api/courses \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"Flask Fundamentals\",\"description\":\"Learn routing, request handling, and responses\",\"target_date\":\"2026-06-10\",\"status\":\"Not Started\"}"
```

Success response (`201 Created`):

```json
{
  "id": 1,
  "name": "Flask Fundamentals",
  "description": "Learn routing, request handling, and responses",
  "target_date": "2026-06-10",
  "status": "Not Started",
  "created_at": "2026-05-19T10:20:00.123456+00:00"
}
```

### B. Get All Courses

- Method: `GET`
- URL: `/api/courses`

Example command:

```bash
curl http://127.0.0.1:5000/api/courses
```

Success response (`200 OK`):

```json
[
  {
    "id": 1,
    "name": "Flask Fundamentals",
    "description": "Learn routing, request handling, and responses",
    "target_date": "2026-06-10",
    "status": "Not Started",
    "created_at": "2026-05-19T10:20:00.123456+00:00"
  }
]
```

### C. Get Course Statistics

- Method: `GET`
- URL: `/api/courses/stats`

This endpoint returns a summary of how many courses exist and how many belong to each allowed status.

Example command:

```bash
curl http://127.0.0.1:5000/api/courses/stats
```

Success response (`200 OK`):

```json
{
  "total_courses": 3,
  "courses_by_status": {
    "Completed": 1,
    "In Progress": 1,
    "Not Started": 1
  }
}
```

### D. Get One Course

- Method: `GET`
- URL: `/api/courses/<id>`

Example command:

```bash
curl http://127.0.0.1:5000/api/courses/1
```

If not found (`404 Not Found`):

```json
{
  "error": "Course not found"
}
```

### E. Update Course

- Method: `PUT`
- URL: `/api/courses/<id>`
- Note: send all required fields in the body.

Request body:

```json
{
  "name": "Flask Fundamentals - Updated",
  "description": "Build full CRUD APIs with Flask",
  "target_date": "2026-06-20",
  "status": "In Progress"
}
```

Example command:

```bash
curl -X PUT http://127.0.0.1:5000/api/courses/1 \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"Flask Fundamentals - Updated\",\"description\":\"Build full CRUD APIs with Flask\",\"target_date\":\"2026-06-20\",\"status\":\"In Progress\"}"
```

### F. Delete Course

- Method: `DELETE`
- URL: `/api/courses/<id>`

Example command:

```bash
curl -X DELETE http://127.0.0.1:5000/api/courses/1
```

Success response (`200 OK`):

```json
{
  "message": "Course 1 deleted"
}
```

## 6. Testing Instructions

You can test the API manually using curl or tools like Postman.

Suggested test flow:

1. Create a course (`POST /api/courses`)
2. List all courses (`GET /api/courses`)
3. Check statistics (`GET /api/courses/stats`) and confirm the new course appears in the correct status bucket
4. Get one course by id (`GET /api/courses/1`)
5. Update it (`PUT /api/courses/1`) and change the status
6. Check statistics again (`GET /api/courses/stats`) and confirm the status counts changed as expected
7. Delete it (`DELETE /api/courses/1`)
8. Check statistics one more time (`GET /api/courses/stats`) and confirm `total_courses` decreased
9. Try fetching it again to confirm `404`

Statistics endpoint test:

```bash
curl http://127.0.0.1:5000/api/courses/stats
```

What to verify:

- `total_courses` matches the number of items returned by `GET /api/courses`
- `courses_by_status` includes `Completed`, `In Progress`, and `Not Started`
- each status count changes correctly after updating or deleting a course

Validation tests:

- Missing field test:

```bash
curl -X POST http://127.0.0.1:5000/api/courses \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"Only Name\"}"
```

- Invalid status test:

```bash
curl -X POST http://127.0.0.1:5000/api/courses \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"API Design\",\"description\":\"Status test\",\"target_date\":\"2026-07-01\",\"status\":\"Done\"}"
```

- Invalid date format test:

```bash
curl -X POST http://127.0.0.1:5000/api/courses \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"Date Test\",\"description\":\"Date format check\",\"target_date\":\"07-01-2026\",\"status\":\"Not Started\"}"
```

## 7. Troubleshooting Common Issues

### Issue: `ModuleNotFoundError: No module named 'flask'`

Cause:
- Flask is not installed in your current environment.

Fix:

```bash
pip install -r requirements.txt
```

Also verify your virtual environment is activated.

### Issue: Server does not start on port 5000

Cause:
- Another process is already using port 5000.

Fix:
- Stop the other process, or set another port in `app.py`.

### Issue: `500` error mentioning data file read/write

Cause:
- `courses.json` is corrupted, locked, or inaccessible.

Fix:
1. Stop the app.
2. Open `courses.json` and verify it contains valid JSON list data (example: `[]`).
3. Save and restart the app.

### Issue: `404 Course not found`

Cause:
- The requested course id does not exist.

Fix:
- Call `GET /api/courses` first and use an existing id.

## 8. Project Structure Explanation

```text
learning_project/
  app.py
  courses.json
  requirements.txt
  README.md
```

- `app.py`
  - Main Flask application
  - Contains route handlers, validation helpers, and file operations

- `courses.json`
  - Simple storage file for all courses
  - Automatically created with `[]` when missing

- `requirements.txt`
  - Python dependencies needed to run the project

- `README.md`
  - Beginner documentation for setup, usage, and troubleshooting

## Beginner Tips

- REST API methods map to actions:
  - `POST` = create
  - `GET` = read
  - `PUT` = update
  - `DELETE` = remove
- Start with one endpoint at a time and test every change.
- Keep request JSON field names exactly as documented.
