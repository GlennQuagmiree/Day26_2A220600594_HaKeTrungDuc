import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "database.db"

def init_db():
    print(f"Initializing database at {DB_PATH}")
    if DB_PATH.exists():
        DB_PATH.unlink()
        
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Create tables
    cursor.execute('''
        CREATE TABLE students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            cohort TEXT NOT NULL,
            score INTEGER NOT NULL
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            credits INTEGER NOT NULL
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE enrollments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            course_id INTEGER NOT NULL,
            grade TEXT,
            FOREIGN KEY (student_id) REFERENCES students(id),
            FOREIGN KEY (course_id) REFERENCES courses(id)
        )
    ''')
    
    # Insert seed data
    students = [
        ('Alice Smith', 'A1', 95),
        ('Bob Jones', 'A1', 82),
        ('Charlie Brown', 'B2', 78),
        ('Diana Prince', 'A1', 99),
        ('Evan Wright', 'B2', 88)
    ]
    cursor.executemany("INSERT INTO students (name, cohort, score) VALUES (?, ?, ?)", students)
    
    courses = [
        ('Introduction to Computer Science', 4),
        ('Data Structures', 4),
        ('Algorithms', 4)
    ]
    cursor.executemany("INSERT INTO courses (title, credits) VALUES (?, ?)", courses)
    
    enrollments = [
        (1, 1, 'A'),
        (1, 2, 'B+'),
        (2, 1, 'B'),
        (3, 1, 'C+'),
        (4, 2, 'A'),
        (5, 3, 'A-')
    ]
    cursor.executemany("INSERT INTO enrollments (student_id, course_id, grade) VALUES (?, ?, ?)", enrollments)
    
    conn.commit()
    conn.close()
    print("Database initialization complete.")

if __name__ == "__main__":
    init_db()
