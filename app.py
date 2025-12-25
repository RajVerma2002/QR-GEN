"""
Admit Card Verification System - Main Flask Application
========================================================
This is the main backend application that handles:
- Database operations
- Excel file upload and processing
- QR code generation
- Candidate verification API

Author: QR-Gen System
Date: December 2024
"""

import os
import sqlite3
from flask import Flask, render_template, request, jsonify, redirect, url_for, flash, send_file
from werkzeug.utils import secure_filename
import pandas as pd
from datetime import datetime, date
from io import BytesIO

# Import our custom modules
from database import (init_db, get_db_connection, add_candidate, get_candidate, 
                      get_all_candidates, check_attendance_today, mark_attendance,
                      get_attendance_by_date, get_attendance_count_today, get_all_attendance_dates)
from qr_generator import generate_qr_code, generate_all_qr_codes

# ============================================
# Flask App Configuration
# ============================================

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-in-production'  # Change this in production!

# Configuration for file uploads
UPLOAD_FOLDER = 'uploads'
QR_FOLDER = 'static/qr_codes'
ALLOWED_EXTENSIONS = {'xlsx', 'xls'}

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['QR_FOLDER'] = QR_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Create necessary folders if they don't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(QR_FOLDER, exist_ok=True)
os.makedirs('static', exist_ok=True)
os.makedirs('templates', exist_ok=True)

# Initialize the database when app starts
init_db()


# ============================================
# Helper Functions
# ============================================

def allowed_file(filename):
    """
    Check if the uploaded file has an allowed extension.
    
    Args:
        filename: Name of the uploaded file
        
    Returns:
        Boolean indicating if file extension is allowed
    """
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def process_excel_file(filepath):
    """
    Process an Excel file and import data into the database.
    
    Args:
        filepath: Path to the Excel file
        
    Returns:
        Tuple of (success_count, error_count, errors_list)
    """
    try:
        # Read the Excel file using pandas
        df = pd.read_excel(filepath)
        
        # Expected columns (case-insensitive matching)
        required_columns = ['Application No', 'Name', 'Post', 'DOB', 'Profile Picture URL', 'Signature URL']
        
        # Normalize column names (strip whitespace)
        df.columns = df.columns.str.strip()
        
        # Check if all required columns exist
        missing_columns = []
        for col in required_columns:
            if col not in df.columns:
                # Try case-insensitive match
                found = False
                for actual_col in df.columns:
                    if actual_col.lower() == col.lower():
                        df.rename(columns={actual_col: col}, inplace=True)
                        found = True
                        break
                if not found:
                    missing_columns.append(col)
        
        if missing_columns:
            return 0, 0, [f"Missing columns: {', '.join(missing_columns)}"]
        
        success_count = 0
        error_count = 0
        errors = []
        
        # Process each row
        for index, row in df.iterrows():
            try:
                # Extract data from row
                application_no = str(row['Application No']).strip()
                name = str(row['Name']).strip()
                post = str(row['Post']).strip()
                
                # Handle DOB - could be datetime or string
                dob = row['DOB']
                if isinstance(dob, datetime):
                    dob = dob.strftime('%Y-%m-%d')
                else:
                    dob = str(dob).strip()
                
                profile_pic_url = str(row['Profile Picture URL']).strip()
                signature_url = str(row['Signature URL']).strip()
                
                # Validate required fields
                if not application_no or application_no == 'nan':
                    errors.append(f"Row {index + 2}: Application No is required")
                    error_count += 1
                    continue
                
                # Add to database
                add_candidate(
                    application_no=application_no,
                    name=name,
                    post=post,
                    dob=dob,
                    profile_pic_url=profile_pic_url,
                    signature_url=signature_url
                )
                
                # Generate QR code for this candidate
                generate_qr_code(application_no, app.config['QR_FOLDER'])
                
                success_count += 1
                
            except Exception as e:
                errors.append(f"Row {index + 2}: {str(e)}")
                error_count += 1
        
        return success_count, error_count, errors
        
    except Exception as e:
        return 0, 0, [f"Error reading Excel file: {str(e)}"]


# ============================================
# Web Routes
# ============================================

@app.route('/')
def index():
    """
    Home page - QR Code Scanner Interface
    """
    return render_template('index.html')


@app.route('/admin')
def admin():
    """
    Admin page - Upload Excel files and manage data
    """
    candidates = get_all_candidates()
    today_attendance = get_attendance_by_date()
    attendance_dates = get_all_attendance_dates()
    today = date.today().isoformat()
    return render_template('admin.html', 
                         candidates=candidates, 
                         today_attendance=today_attendance,
                         attendance_dates=attendance_dates,
                         today=today)


@app.route('/upload', methods=['POST'])
def upload_file():
    """
    Handle Excel file upload from admin page
    """
    # Check if file was included in request
    if 'file' not in request.files:
        flash('No file selected', 'error')
        return redirect(url_for('admin'))
    
    file = request.files['file']
    
    # Check if file was actually selected
    if file.filename == '':
        flash('No file selected', 'error')
        return redirect(url_for('admin'))
    
    # Validate file type and process
    if file and allowed_file(file.filename):
        # Secure the filename to prevent security issues
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        # Save the file
        file.save(filepath)
        
        # Process the Excel file
        success, errors_count, error_messages = process_excel_file(filepath)
        
        if success > 0:
            flash(f'Successfully imported {success} records!', 'success')
        
        if errors_count > 0:
            flash(f'{errors_count} records had errors. Check below for details.', 'warning')
            for error in error_messages[:5]:  # Show first 5 errors
                flash(error, 'error')
        
        # Clean up uploaded file
        os.remove(filepath)
        
        return redirect(url_for('admin'))
    else:
        flash('Invalid file type. Please upload an Excel file (.xlsx or .xls)', 'error')
        return redirect(url_for('admin'))


# ============================================
# API Routes
# ============================================

@app.route('/api/verify/<application_no>')
def verify_candidate(application_no):
    """
    API endpoint to verify a candidate by Application No.
    Called when QR code is scanned.
    Also checks if candidate has already marked attendance today.
    
    Args:
        application_no: The application number from QR code
        
    Returns:
        JSON response with candidate details or error message
    """
    try:
        # Clean the application number
        application_no = application_no.strip()
        
        # Fetch candidate from database
        candidate = get_candidate(application_no)
        
        if candidate:
            # Check if already attended today
            existing_attendance = check_attendance_today(application_no)
            
            if existing_attendance:
                # Already attended - return warning
                return jsonify({
                    'success': True,
                    'already_attended': True,
                    'message': f'⚠️ Candidate already verified today at {existing_attendance["check_in_time"][:19]}',
                    'data': {
                        'application_no': candidate['application_no'],
                        'name': candidate['name'],
                        'post': candidate['post'],
                        'dob': candidate['dob'],
                        'profile_pic_url': candidate['profile_pic_url'],
                        'signature_url': candidate['signature_url'],
                        'attendance_time': existing_attendance['check_in_time']
                    }
                })
            
            # Candidate found and not yet attended - return success response
            return jsonify({
                'success': True,
                'already_attended': False,
                'message': 'Candidate verified successfully!',
                'data': {
                    'application_no': candidate['application_no'],
                    'name': candidate['name'],
                    'post': candidate['post'],
                    'dob': candidate['dob'],
                    'profile_pic_url': candidate['profile_pic_url'],
                    'signature_url': candidate['signature_url']
                }
            })
        else:
            # Candidate not found - return error response
            return jsonify({
                'success': False,
                'message': f'No record found for Application No: {application_no}',
                'data': None
            }), 404
            
    except Exception as e:
        # Handle any errors
        return jsonify({
            'success': False,
            'message': f'Error verifying candidate: {str(e)}',
            'data': None
        }), 500


@app.route('/api/candidates')
def list_candidates():
    """
    API endpoint to get all candidates.
    Useful for admin panel.
    
    Returns:
        JSON response with list of all candidates
    """
    try:
        candidates = get_all_candidates()
        return jsonify({
            'success': True,
            'count': len(candidates),
            'data': candidates
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e),
            'data': None
        }), 500


@app.route('/api/generate-qr/<application_no>')
def generate_single_qr(application_no):
    """
    API endpoint to generate QR code for a single candidate.
    
    Args:
        application_no: The application number
        
    Returns:
        JSON response with QR code file path
    """
    try:
        qr_path = generate_qr_code(application_no, app.config['QR_FOLDER'])
        return jsonify({
            'success': True,
            'message': 'QR code generated successfully!',
            'qr_path': qr_path
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500


@app.route('/api/generate-all-qr')
def generate_all_qr():
    """
    API endpoint to generate QR codes for all candidates.
    
    Returns:
        JSON response with count of generated QR codes
    """
    try:
        candidates = get_all_candidates()
        count = 0
        for candidate in candidates:
            generate_qr_code(candidate['application_no'], app.config['QR_FOLDER'])
            count += 1
        
        return jsonify({
            'success': True,
            'message': f'Generated {count} QR codes successfully!',
            'count': count
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500


# ============================================
# Attendance API Routes
# ============================================

@app.route('/api/mark-attendance', methods=['POST'])
def api_mark_attendance():
    """
    API endpoint to mark attendance for a candidate.
    
    Request JSON:
        application_no: The application number
        name: Candidate name
        post: Candidate post
        
    Returns:
        JSON response with attendance status
    """
    try:
        data = request.get_json()
        
        application_no = data.get('application_no', '').strip()
        name = data.get('name', '').strip()
        post = data.get('post', '').strip()
        
        if not application_no:
            return jsonify({
                'success': False,
                'message': 'Application number is required'
            }), 400
        
        # Mark attendance
        result = mark_attendance(application_no, name, post)
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': '✅ Attendance marked successfully!',
                'attendance_date': result['attendance_date'],
                'check_in_time': result['check_in_time']
            })
        else:
            return jsonify({
                'success': False,
                'message': result['message']
            }), 409  # Conflict - already attended
            
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error marking attendance: {str(e)}'
        }), 500


@app.route('/api/attendance/today')
def get_today_attendance():
    """
    API endpoint to get today's attendance records.
    
    Returns:
        JSON response with attendance list
    """
    try:
        records = get_attendance_by_date()
        return jsonify({
            'success': True,
            'date': date.today().isoformat(),
            'count': len(records),
            'data': records
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500


@app.route('/api/attendance/<attendance_date>')
def get_attendance_for_date(attendance_date):
    """
    API endpoint to get attendance records for a specific date.
    
    Args:
        attendance_date: Date in YYYY-MM-DD format
        
    Returns:
        JSON response with attendance list
    """
    try:
        records = get_attendance_by_date(attendance_date)
        return jsonify({
            'success': True,
            'date': attendance_date,
            'count': len(records),
            'data': records
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500


@app.route('/api/attendance/dates')
def get_attendance_dates():
    """
    API endpoint to get all dates with attendance records.
    
    Returns:
        JSON response with list of dates
    """
    try:
        dates = get_all_attendance_dates()
        return jsonify({
            'success': True,
            'dates': dates
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500


@app.route('/download-attendance/<attendance_date>')
def download_attendance_excel(attendance_date):
    """
    Download attendance records for a specific date as Excel file.
    
    Args:
        attendance_date: Date in YYYY-MM-DD format
        
    Returns:
        Excel file download
    """
    try:
        records = get_attendance_by_date(attendance_date)
        
        if not records:
            flash(f'No attendance records found for {attendance_date}', 'warning')
            return redirect(url_for('admin'))
        
        # Create DataFrame
        df = pd.DataFrame(records)
        
        # Rename columns for better readability
        df = df.rename(columns={
            'application_no': 'Application No',
            'name': 'Name',
            'post': 'Post',
            'attendance_date': 'Date',
            'check_in_time': 'Check-in Time'
        })
        
        # Remove id column
        if 'id' in df.columns:
            df = df.drop('id', axis=1)
        
        # Add serial number
        df.insert(0, 'S.No', range(1, len(df) + 1))
        
        # Create Excel file in memory
        output = BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name='Attendance')
            
            # Auto-adjust column widths
            worksheet = writer.sheets['Attendance']
            for idx, col in enumerate(df.columns):
                max_length = max(
                    df[col].astype(str).map(len).max(),
                    len(col)
                ) + 2
                worksheet.column_dimensions[chr(65 + idx)].width = max_length
        
        output.seek(0)
        
        # Generate filename
        filename = f'Attendance_{attendance_date}.xlsx'
        
        return send_file(
            output,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            as_attachment=True,
            download_name=filename
        )
        
    except Exception as e:
        flash(f'Error generating Excel file: {str(e)}', 'error')
        return redirect(url_for('admin'))


@app.route('/download-attendance-today')
def download_today_attendance():
    """
    Download today's attendance as Excel file.
    """
    return download_attendance_excel(date.today().isoformat())


# ============================================
# Main Entry Point
# ============================================

if __name__ == '__main__':
    print("=" * 50)
    print("Admit Card Verification System")
    print("=" * 50)
    print("\nStarting Flask server...")
    print("Scanner Interface: http://127.0.0.1:5000/")
    print("Admin Panel: http://127.0.0.1:5000/admin")
    print("\nPress Ctrl+C to stop the server")
    print("=" * 50)
    
    # Run the Flask development server
    # Set debug=False in production!
    app.run(debug=True, host='0.0.0.0', port=5000)
