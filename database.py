"""
Database Module for Admit Card Verification System
===================================================
This module handles all database operations including:
- Database initialization and table creation
- CRUD operations for candidates
- Attendance tracking

Database Schema:
- candidates table with fields:
  - application_no (PRIMARY KEY)
  - name
  - post
  - dob (Date of Birth)
  - profile_pic_url
  - signature_url
  - created_at (timestamp)
  - updated_at (timestamp)

- attendance table with fields:
  - id (PRIMARY KEY, auto-increment)
  - application_no (FOREIGN KEY)
  - attendance_date (date)
  - check_in_time (timestamp)
  - name, post (denormalized for easy export)
"""

import sqlite3
from datetime import datetime, date

# Database file path
DATABASE_PATH = 'admit_cards.db'


def get_db_connection():
    """
    Create and return a database connection.
    Uses Row factory for dictionary-like access to results.
    
    Returns:
        sqlite3.Connection object
    """
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row  # This allows accessing columns by name
    return conn


def init_db():
    """
    Initialize the database by creating necessary tables.
    This function is idempotent - safe to call multiple times.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Create candidates table
    # Using TEXT for application_no as it might contain letters
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS candidates (
            application_no TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            post TEXT NOT NULL,
            dob TEXT NOT NULL,
            profile_pic_url TEXT,
            signature_url TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create index on application_no for faster lookups
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_application_no 
        ON candidates(application_no)
    ''')
    
    # Create attendance table for tracking daily attendance
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            application_no TEXT NOT NULL,
            name TEXT NOT NULL,
            post TEXT NOT NULL,
            attendance_date DATE NOT NULL,
            check_in_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(application_no, attendance_date),
            FOREIGN KEY (application_no) REFERENCES candidates(application_no)
        )
    ''')
    
    # Create index on attendance_date for faster daily queries
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_attendance_date 
        ON attendance(attendance_date)
    ''')
    
    conn.commit()
    conn.close()
    
    print("Database initialized successfully!")


def add_candidate(application_no, name, post, dob, profile_pic_url='', signature_url=''):
    """
    Add a new candidate to the database or update if exists.
    Uses INSERT OR REPLACE for upsert behavior.
    
    Args:
        application_no: Unique application number (PRIMARY KEY)
        name: Candidate's full name
        post: Post/position applied for
        dob: Date of birth (string format)
        profile_pic_url: URL to profile picture
        signature_url: URL to signature image
        
    Returns:
        Boolean indicating success
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Use INSERT OR REPLACE to handle both insert and update
        cursor.execute('''
            INSERT OR REPLACE INTO candidates 
            (application_no, name, post, dob, profile_pic_url, signature_url, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            application_no,
            name,
            post,
            dob,
            profile_pic_url,
            signature_url,
            datetime.now().isoformat()
        ))
        
        conn.commit()
        return True
        
    except sqlite3.Error as e:
        print(f"Database error: {e}")
        return False
        
    finally:
        conn.close()


def get_candidate(application_no):
    """
    Retrieve a candidate by their application number.
    
    Args:
        application_no: The application number to search for
        
    Returns:
        Dictionary with candidate data or None if not found
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            SELECT application_no, name, post, dob, profile_pic_url, signature_url
            FROM candidates
            WHERE application_no = ?
        ''', (application_no,))
        
        row = cursor.fetchone()
        
        if row:
            # Convert Row object to dictionary
            return {
                'application_no': row['application_no'],
                'name': row['name'],
                'post': row['post'],
                'dob': row['dob'],
                'profile_pic_url': row['profile_pic_url'],
                'signature_url': row['signature_url']
            }
        return None
        
    except sqlite3.Error as e:
        print(f"Database error: {e}")
        return None
        
    finally:
        conn.close()


def get_all_candidates():
    """
    Retrieve all candidates from the database.
    
    Returns:
        List of dictionaries containing candidate data
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            SELECT application_no, name, post, dob, profile_pic_url, signature_url
            FROM candidates
            ORDER BY application_no
        ''')
        
        rows = cursor.fetchall()
        
        # Convert each Row to dictionary
        candidates = []
        for row in rows:
            candidates.append({
                'application_no': row['application_no'],
                'name': row['name'],
                'post': row['post'],
                'dob': row['dob'],
                'profile_pic_url': row['profile_pic_url'],
                'signature_url': row['signature_url']
            })
        
        return candidates
        
    except sqlite3.Error as e:
        print(f"Database error: {e}")
        return []
        
    finally:
        conn.close()


def delete_candidate(application_no):
    """
    Delete a candidate from the database.
    
    Args:
        application_no: The application number of candidate to delete
        
    Returns:
        Boolean indicating success
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            DELETE FROM candidates
            WHERE application_no = ?
        ''', (application_no,))
        
        conn.commit()
        return cursor.rowcount > 0  # True if a row was deleted
        
    except sqlite3.Error as e:
        print(f"Database error: {e}")
        return False
        
    finally:
        conn.close()


def get_candidate_count():
    """
    Get the total number of candidates in the database.
    
    Returns:
        Integer count of candidates
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('SELECT COUNT(*) FROM candidates')
        count = cursor.fetchone()[0]
        return count
        
    except sqlite3.Error as e:
        print(f"Database error: {e}")
        return 0
        
    finally:
        conn.close()


def clear_all_candidates():
    """
    Delete all candidates from the database.
    Use with caution!
    
    Returns:
        Boolean indicating success
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('DELETE FROM candidates')
        conn.commit()
        return True
        
    except sqlite3.Error as e:
        print(f"Database error: {e}")
        return False
        
    finally:
        conn.close()


# ============================================
# Attendance Functions
# ============================================

def check_attendance_today(application_no):
    """
    Check if a candidate has already marked attendance today.
    
    Args:
        application_no: The application number to check
        
    Returns:
        Dictionary with attendance info if found, None otherwise
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    today = date.today().isoformat()
    
    try:
        cursor.execute('''
            SELECT id, application_no, name, post, attendance_date, check_in_time
            FROM attendance
            WHERE application_no = ? AND attendance_date = ?
        ''', (application_no, today))
        
        row = cursor.fetchone()
        
        if row:
            return {
                'id': row['id'],
                'application_no': row['application_no'],
                'name': row['name'],
                'post': row['post'],
                'attendance_date': row['attendance_date'],
                'check_in_time': row['check_in_time']
            }
        return None
        
    except sqlite3.Error as e:
        print(f"Database error: {e}")
        return None
        
    finally:
        conn.close()


def mark_attendance(application_no, name, post):
    """
    Mark attendance for a candidate for today.
    
    Args:
        application_no: Candidate's application number
        name: Candidate's name
        post: Candidate's post
        
    Returns:
        Dictionary with result info
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    today = date.today().isoformat()
    check_in_time = datetime.now().isoformat()
    
    try:
        cursor.execute('''
            INSERT INTO attendance (application_no, name, post, attendance_date, check_in_time)
            VALUES (?, ?, ?, ?, ?)
        ''', (application_no, name, post, today, check_in_time))
        
        conn.commit()
        
        return {
            'success': True,
            'message': 'Attendance marked successfully',
            'attendance_date': today,
            'check_in_time': check_in_time
        }
        
    except sqlite3.IntegrityError:
        # Already marked attendance today
        return {
            'success': False,
            'message': 'Attendance already marked for today',
            'attendance_date': today
        }
        
    except sqlite3.Error as e:
        print(f"Database error: {e}")
        return {
            'success': False,
            'message': f'Database error: {str(e)}'
        }
        
    finally:
        conn.close()


def get_attendance_by_date(attendance_date=None):
    """
    Get all attendance records for a specific date.
    
    Args:
        attendance_date: Date string in YYYY-MM-DD format. Defaults to today.
        
    Returns:
        List of attendance records
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    if attendance_date is None:
        attendance_date = date.today().isoformat()
    
    try:
        cursor.execute('''
            SELECT id, application_no, name, post, attendance_date, check_in_time
            FROM attendance
            WHERE attendance_date = ?
            ORDER BY check_in_time ASC
        ''', (attendance_date,))
        
        rows = cursor.fetchall()
        
        records = []
        for row in rows:
            records.append({
                'id': row['id'],
                'application_no': row['application_no'],
                'name': row['name'],
                'post': row['post'],
                'attendance_date': row['attendance_date'],
                'check_in_time': row['check_in_time']
            })
        
        return records
        
    except sqlite3.Error as e:
        print(f"Database error: {e}")
        return []
        
    finally:
        conn.close()


def get_attendance_count_today():
    """
    Get the count of attendance records for today.
    
    Returns:
        Integer count
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    today = date.today().isoformat()
    
    try:
        cursor.execute('''
            SELECT COUNT(*) FROM attendance
            WHERE attendance_date = ?
        ''', (today,))
        
        count = cursor.fetchone()[0]
        return count
        
    except sqlite3.Error as e:
        print(f"Database error: {e}")
        return 0
        
    finally:
        conn.close()


def get_all_attendance_dates():
    """
    Get list of all dates that have attendance records.
    
    Returns:
        List of date strings
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            SELECT DISTINCT attendance_date 
            FROM attendance 
            ORDER BY attendance_date DESC
        ''')
        
        rows = cursor.fetchall()
        return [row['attendance_date'] for row in rows]
        
    except sqlite3.Error as e:
        print(f"Database error: {e}")
        return []
        
    finally:
        conn.close()


# ============================================
# Test the module if run directly
# ============================================

if __name__ == '__main__':
    # Initialize database
    init_db()
    
    # Add a test candidate
    print("\nAdding test candidate...")
    add_candidate(
        application_no='TEST001',
        name='John Doe',
        post='Software Engineer',
        dob='1995-01-15',
        profile_pic_url='https://via.placeholder.com/150',
        signature_url='https://via.placeholder.com/200x50'
    )
    
    # Retrieve the candidate
    print("\nRetrieving test candidate...")
    candidate = get_candidate('TEST001')
    if candidate:
        print(f"Found: {candidate['name']} - {candidate['post']}")
    
    # Get all candidates
    print(f"\nTotal candidates: {get_candidate_count()}")
    
    # Clean up test data
    delete_candidate('TEST001')
    print("\nTest candidate deleted.")
