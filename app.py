from flask import Flask, render_template, request, redirect, url_for, jsonify
from database import create_table, get_db_connection
import re

app = Flask(__name__)

create_table()

# =========================================================
# HELPER FUNCTIONS
# =========================================================

def validate_student(name, email, age, course, marks):
    errors = []

    if not name.strip():
        errors.append("Name is required.")
    elif len(name.strip()) < 2:
        errors.append("Name must contain at least 2 characters.")

    if not email.strip():
        errors.append("Email is required.")
    elif not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
        errors.append("Enter a valid email address.")

    try:
        age = int(age)

        if age < 5 or age > 100:
            errors.append("Age must be between 5 and 100.")

    except (ValueError, TypeError):
        errors.append("Age must be a valid number.")

    if not course.strip():
        errors.append("Course is required.")

    try:
        marks = float(marks)

        if marks < 0 or marks > 100:
            errors.append("Marks must be between 0 and 100.")

    except (ValueError, TypeError):
        errors.append("Marks must be a valid number.")

    return errors


# =========================================================
# DASHBOARD
# =========================================================

@app.route("/")
def home():

    connection = get_db_connection()

    total_students = connection.execute(
        "SELECT COUNT(*) FROM students"
    ).fetchone()[0]

    average_marks = connection.execute(
        "SELECT AVG(marks) FROM students"
    ).fetchone()[0]

    highest_marks = connection.execute(
        "SELECT MAX(marks) FROM students"
    ).fetchone()[0]

    lowest_marks = connection.execute(
        "SELECT MIN(marks) FROM students"
    ).fetchone()[0]

    recent_students = connection.execute(
        """
        SELECT * FROM students
        ORDER BY id DESC
        LIMIT 5
        """
    ).fetchall()

    connection.close()

    if average_marks is None:
        average_marks = 0

    if highest_marks is None:
        highest_marks = 0

    if lowest_marks is None:
        lowest_marks = 0

    return render_template(
        "dashboard.html",
        total_students=total_students,
        average_marks=round(average_marks, 2),
        highest_marks=highest_marks,
        lowest_marks=lowest_marks,
        recent_students=recent_students
    )


# =========================================================
# ADD STUDENT
# =========================================================

@app.route("/add", methods=["GET", "POST"])
def add_student():

    errors = []

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        age = request.form.get("age", "").strip()
        course = request.form.get("course", "").strip()
        marks = request.form.get("marks", "").strip()

        errors = validate_student(
            name,
            email,
            age,
            course,
            marks
        )

        if not errors:

            connection = get_db_connection()

            try:

                connection.execute(
                    """
                    INSERT INTO students
                    (name, email, age, course, marks)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        name,
                        email,
                        int(age),
                        course,
                        float(marks)
                    )
                )

                connection.commit()

            except Exception as e:

                connection.rollback()

                if "UNIQUE constraint failed" in str(e):
                    errors.append("Email already exists.")
                else:
                    errors.append(
                        "Something went wrong while adding the student."
                    )

            finally:
                connection.close()

            if not errors:
                return redirect(url_for("students"))

    return render_template(
        "add_student.html",
        errors=errors
    )


# =========================================================
# VIEW / SEARCH STUDENTS
# =========================================================

@app.route("/students")
def students():

    search = request.args.get("search", "").strip()

    connection = get_db_connection()

    if search:

        students = connection.execute(
            """
            SELECT * FROM students
            WHERE name LIKE ?
               OR email LIKE ?
               OR course LIKE ?
            ORDER BY id DESC
            """,
            (
                f"%{search}%",
                f"%{search}%",
                f"%{search}%"
            )
        ).fetchall()

    else:

        students = connection.execute(
            """
            SELECT * FROM students
            ORDER BY id DESC
            """
        ).fetchall()

    connection.close()

    return render_template(
        "students.html",
        students=students,
        search=search
    )


# =========================================================
# VIEW INDIVIDUAL STUDENT
# =========================================================

@app.route("/students/<int:id>")
def student_detail(id):

    connection = get_db_connection()

    student = connection.execute(
        "SELECT * FROM students WHERE id = ?",
        (id,)
    ).fetchone()

    connection.close()

    if student is None:
        return "Student not found", 404

    return render_template(
        "student_detail.html",
        student=student
    )


# =========================================================
# EDIT STUDENT
# =========================================================

@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_student(id):

    connection = get_db_connection()

    student = connection.execute(
        "SELECT * FROM students WHERE id = ?",
        (id,)
    ).fetchone()

    connection.close()

    if student is None:
        return "Student not found", 404

    errors = []

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        age = request.form.get("age", "").strip()
        course = request.form.get("course", "").strip()
        marks = request.form.get("marks", "").strip()

        errors = validate_student(
            name,
            email,
            age,
            course,
            marks
        )

        if not errors:

            connection = get_db_connection()

            try:

                existing_student = connection.execute(
                    """
                    SELECT id FROM students
                    WHERE email = ? AND id != ?
                    """,
                    (email, id)
                ).fetchone()

                if existing_student:

                    errors.append("Email already exists.")

                else:

                    connection.execute(
                        """
                        UPDATE students
                        SET name = ?,
                            email = ?,
                            age = ?,
                            course = ?,
                            marks = ?
                        WHERE id = ?
                        """,
                        (
                            name,
                            email,
                            int(age),
                            course,
                            float(marks),
                            id
                        )
                    )

                    connection.commit()

            except Exception:

                connection.rollback()

                errors.append(
                    "Something went wrong while updating the student."
                )

            finally:
                connection.close()

            if not errors:
                return redirect(url_for("students"))

    return render_template(
        "edit_student.html",
        student=student,
        errors=errors
    )


# =========================================================
# DELETE STUDENT
# =========================================================

@app.route("/delete/<int:id>", methods=["POST"])
def delete_student(id):

    connection = get_db_connection()

    student = connection.execute(
        "SELECT id FROM students WHERE id = ?",
        (id,)
    ).fetchone()

    if student is None:

        connection.close()

        return "Student not found", 404

    connection.execute(
        "DELETE FROM students WHERE id = ?",
        (id,)
    )

    connection.commit()
    connection.close()

    return redirect(url_for("students"))


# =========================================================
# REST API
# =========================================================

# GET ALL STUDENTS
@app.route("/api/students", methods=["GET"])
def api_get_students():

    connection = get_db_connection()

    students = connection.execute(
        """
        SELECT * FROM students
        ORDER BY id DESC
        """
    ).fetchall()

    connection.close()

    student_list = []

    for student in students:

        student_list.append({
            "id": student["id"],
            "name": student["name"],
            "email": student["email"],
            "age": student["age"],
            "course": student["course"],
            "marks": student["marks"]
        })

    return jsonify({
        "success": True,
        "count": len(student_list),
        "students": student_list
    }), 200


# GET ONE STUDENT
@app.route("/api/students/<int:id>", methods=["GET"])
def api_get_student(id):

    connection = get_db_connection()

    student = connection.execute(
        "SELECT * FROM students WHERE id = ?",
        (id,)
    ).fetchone()

    connection.close()

    if student is None:

        return jsonify({
            "success": False,
            "error": "Student not found"
        }), 404

    return jsonify({
        "success": True,
        "student": {
            "id": student["id"],
            "name": student["name"],
            "email": student["email"],
            "age": student["age"],
            "course": student["course"],
            "marks": student["marks"]
        }
    }), 200


# POST - CREATE STUDENT
@app.route("/api/students", methods=["POST"])
def api_create_student():

    data = request.get_json(silent=True)

    if not data:

        return jsonify({
            "success": False,
            "error": "Request body must contain JSON data."
        }), 400

    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip()
    age = data.get("age", "")
    course = str(data.get("course", "")).strip()
    marks = data.get("marks", "")

    errors = validate_student(
        name,
        email,
        age,
        course,
        marks
    )

    if errors:

        return jsonify({
            "success": False,
            "errors": errors
        }), 400

    connection = get_db_connection()

    try:

        existing_student = connection.execute(
            "SELECT id FROM students WHERE email = ?",
            (email,)
        ).fetchone()

        if existing_student:

            connection.close()

            return jsonify({
                "success": False,
                "error": "Email already exists."
            }), 409

        cursor = connection.execute(
            """
            INSERT INTO students
            (name, email, age, course, marks)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                name,
                email,
                int(age),
                course,
                float(marks)
            )
        )

        connection.commit()

        student_id = cursor.lastrowid

    except Exception:

        connection.rollback()
        connection.close()

        return jsonify({
            "success": False,
            "error": "Something went wrong while creating the student."
        }), 500

    connection.close()

    return jsonify({
        "success": True,
        "message": "Student created successfully.",
        "student_id": student_id
    }), 201


# PUT - UPDATE STUDENT
@app.route("/api/students/<int:id>", methods=["PUT"])
def api_update_student(id):

    data = request.get_json(silent=True)

    if not data:

        return jsonify({
            "success": False,
            "error": "Request body must contain JSON data."
        }), 400

    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip()
    age = data.get("age", "")
    course = str(data.get("course", "")).strip()
    marks = data.get("marks", "")

    errors = validate_student(
        name,
        email,
        age,
        course,
        marks
    )

    if errors:

        return jsonify({
            "success": False,
            "errors": errors
        }), 400

    connection = get_db_connection()

    student = connection.execute(
        "SELECT id FROM students WHERE id = ?",
        (id,)
    ).fetchone()

    if student is None:

        connection.close()

        return jsonify({
            "success": False,
            "error": "Student not found"
        }), 404

    existing_email = connection.execute(
        """
        SELECT id FROM students
        WHERE email = ? AND id != ?
        """,
        (email, id)
    ).fetchone()

    if existing_email:

        connection.close()

        return jsonify({
            "success": False,
            "error": "Email already exists."
        }), 409

    try:

        connection.execute(
            """
            UPDATE students
            SET name = ?,
                email = ?,
                age = ?,
                course = ?,
                marks = ?
            WHERE id = ?
            """,
            (
                name,
                email,
                int(age),
                course,
                float(marks),
                id
            )
        )

        connection.commit()

    except Exception:

        connection.rollback()
        connection.close()

        return jsonify({
            "success": False,
            "error": "Something went wrong while updating the student."
        }), 500

    connection.close()

    return jsonify({
        "success": True,
        "message": "Student updated successfully."
    }), 200


# DELETE STUDENT
@app.route("/api/students/<int:id>", methods=["DELETE"])
def api_delete_student(id):

    connection = get_db_connection()

    student = connection.execute(
        "SELECT id FROM students WHERE id = ?",
        (id,)
    ).fetchone()

    if student is None:

        connection.close()

        return jsonify({
            "success": False,
            "error": "Student not found"
        }), 404

    connection.execute(
        "DELETE FROM students WHERE id = ?",
        (id,)
    )

    connection.commit()
    connection.close()

    return jsonify({
        "success": True,
        "message": "Student deleted successfully."
    }), 200


# =========================================================
# RUN APPLICATION
# =========================================================

if __name__ == "__main__":
    app.run(debug=True)