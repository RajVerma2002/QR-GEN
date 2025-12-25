"""
QR Code Generator Module for Admit Card Verification System
============================================================
This module handles QR code generation for candidates.

Features:
- Generate QR codes containing Application Numbers
- Save QR codes as PNG images
- Batch generation for multiple candidates

QR Code Specifications:
- Contains only the Application Number (for security)
- Error correction level: HIGH (30% can be restored)
- Box size: 10 pixels per box
- Border: 4 boxes
"""

import qrcode
from qrcode.constants import ERROR_CORRECT_H
import os


def generate_qr_code(application_no, output_folder='static/qr_codes'):
    """
    Generate a QR code for a given application number.
    
    The QR code contains only the application number, which will be
    used to look up candidate details from the database when scanned.
    
    Args:
        application_no: The unique application number to encode
        output_folder: Folder path where QR code images will be saved
        
    Returns:
        String path to the generated QR code image
    """
    # Ensure output folder exists
    os.makedirs(output_folder, exist_ok=True)
    
    # Create QR code instance with specific settings
    qr = qrcode.QRCode(
        version=1,  # Version 1 is 21x21 matrix (auto-adjust if needed)
        error_correction=ERROR_CORRECT_H,  # High error correction (30%)
        box_size=10,  # Size of each box in pixels
        border=4,  # Border size (minimum 4 for QR standard)
    )
    
    # Add the application number as data
    # We only encode the application number for security
    qr.add_data(str(application_no))
    qr.make(fit=True)  # Fit=True auto-adjusts version if needed
    
    # Create the QR code image
    # fill_color: Color of the QR code modules (black)
    # back_color: Background color (white)
    img = qr.make_image(fill_color='black', back_color='white')
    
    # Generate filename (sanitize application number for safe filename)
    safe_filename = str(application_no).replace('/', '_').replace('\\', '_')
    filename = f'qr_{safe_filename}.png'
    filepath = os.path.join(output_folder, filename)
    
    # Save the image
    img.save(filepath)
    
    print(f"QR code generated: {filepath}")
    return filepath


def generate_all_qr_codes(candidates_list, output_folder='static/qr_codes'):
    """
    Generate QR codes for multiple candidates.
    
    Args:
        candidates_list: List of dictionaries with 'application_no' key
        output_folder: Folder path where QR code images will be saved
        
    Returns:
        Dictionary with 'success' count and 'failed' list
    """
    results = {
        'success': 0,
        'failed': []
    }
    
    for candidate in candidates_list:
        try:
            application_no = candidate.get('application_no')
            if application_no:
                generate_qr_code(application_no, output_folder)
                results['success'] += 1
            else:
                results['failed'].append({
                    'candidate': candidate,
                    'error': 'Missing application_no'
                })
        except Exception as e:
            results['failed'].append({
                'application_no': candidate.get('application_no', 'Unknown'),
                'error': str(e)
            })
    
    print(f"\nQR Generation Complete!")
    print(f"Success: {results['success']}")
    print(f"Failed: {len(results['failed'])}")
    
    return results


def get_qr_code_path(application_no, base_folder='static/qr_codes'):
    """
    Get the file path for a candidate's QR code.
    
    Args:
        application_no: The application number
        base_folder: Base folder where QR codes are stored
        
    Returns:
        String path to the QR code image, or None if not found
    """
    safe_filename = str(application_no).replace('/', '_').replace('\\', '_')
    filename = f'qr_{safe_filename}.png'
    filepath = os.path.join(base_folder, filename)
    
    if os.path.exists(filepath):
        return filepath
    return None


def delete_qr_code(application_no, base_folder='static/qr_codes'):
    """
    Delete a QR code image file.
    
    Args:
        application_no: The application number
        base_folder: Base folder where QR codes are stored
        
    Returns:
        Boolean indicating success
    """
    filepath = get_qr_code_path(application_no, base_folder)
    
    if filepath and os.path.exists(filepath):
        os.remove(filepath)
        print(f"Deleted QR code: {filepath}")
        return True
    
    return False


# ============================================
# Standalone Script for Batch QR Generation
# ============================================

if __name__ == '__main__':
    """
    Run this script directly to generate QR codes for all candidates
    in the database.
    
    Usage:
        python qr_generator.py
    """
    print("=" * 50)
    print("QR Code Batch Generator")
    print("=" * 50)
    
    # Import database functions
    from database import init_db, get_all_candidates
    
    # Initialize database (in case it doesn't exist)
    init_db()
    
    # Get all candidates
    candidates = get_all_candidates()
    
    if not candidates:
        print("\nNo candidates found in database.")
        print("Please upload an Excel file through the admin panel first.")
        print("Admin URL: http://127.0.0.1:5000/admin")
    else:
        print(f"\nFound {len(candidates)} candidates.")
        print("Generating QR codes...\n")
        
        # Generate QR codes
        results = generate_all_qr_codes(candidates)
        
        print("\n" + "=" * 50)
        print("Generation Complete!")
        print(f"QR codes saved in: static/qr_codes/")
        print("=" * 50)
