# Student Management System

A basic Student Management System built using Python, Flask, SQLite, HTML, CSS, and JavaScript.

## Features

* Add student
* View all students
* View individual student
* Update student details
* Delete student
* Search students
* Basic form validation
* Store student data in SQLite database
* REST APIs using GET, POST, PUT, and DELETE
* Simple HTML/CSS interface
* JavaScript for search interaction and delete confirmation

## Technologies Used

* Python
* Flask
* SQLite
* HTML
* CSS
* JavaScript
* REST API
* Git & GitHub

## Project Structure
Student Management System
│
├── app.py
├── database.py
├── students.db
├── README.md
│
├── templates
│   ├── base.html
│   ├── dashboard.html
│   ├── students.html
│   ├── add_student.html
│   ├── edit_student.html
│   └── student_detail.html
│
├── static
│   ├── css
│   │   └── style.css
│   └── js
│       └── script.js
│
└── venv

## How to Run

1. Open the project folder in the terminal.

2. Activate the virtual environment:
venv\Scripts\Activate.ps1

3. Run the Flask application:
python app.py

4. Open the application in your browser:
http://127.0.0.1:5000


## REST API Endpoints

| Method | Endpoint             | Purpose          |
| ------ | -------------------- | ---------------- |
| GET    | `/api/students`      | Get all students |
| GET    | `/api/students/<id>` | Get one student  |
| POST   | `/api/students`      | Add a student    |
| PUT    | `/api/students/<id>` | Update a student |
| DELETE | `/api/students/<id>` | Delete a student |

## Purpose

This project was created to practice Python, Flask, SQL database operations, CRUD functionality, REST APIs, HTML/CSS, JavaScript, and Git/GitHub.
