"""
Sample Data Generator for Admit Card Verification System
=========================================================
This script creates a sample Excel file with dummy candidate data
for testing purposes.

Run this script to generate 'sample_candidates.xlsx' file.
"""

import pandas as pd
from datetime import datetime, timedelta
import random


def generate_sample_data():
    """
    Generate sample candidate data for testing.
    Creates 20 sample candidates with realistic data.
    """
    
    # Sample data pools
    first_names = [
        'Rahul', 'Priya', 'Amit', 'Sneha', 'Vikram', 'Anjali', 'Rajesh', 'Kavita',
        'Suresh', 'Meera', 'Arun', 'Deepa', 'Kiran', 'Neha', 'Sanjay', 'Pooja',
        'Manoj', 'Rekha', 'Vijay', 'Sunita', 'Ravi', 'Anita', 'Prakash', 'Geeta'
    ]
    
    last_names = [
        'Sharma', 'Patel', 'Kumar', 'Singh', 'Verma', 'Gupta', 'Joshi', 'Rao',
        'Reddy', 'Nair', 'Menon', 'Das', 'Mehta', 'Shah', 'Iyer', 'Chopra'
    ]
    
    posts = [
        'Junior Engineer',
        'Senior Engineer',
        'Assistant Manager',
        'Data Analyst',
        'Software Developer',
        'System Administrator',
        'Network Engineer',
        'Database Administrator',
        'Technical Officer',
        'Project Coordinator'
    ]
    
    # Generate candidates
    candidates = []
    
    for i in range(1, 21):  # Generate 20 candidates
        # Generate application number
        app_no = f'APP{2024}{i:04d}'  # e.g., APP20240001
        
        # Generate name
        name = f"{random.choice(first_names)} {random.choice(last_names)}"
        
        # Generate post
        post = random.choice(posts)
        
        # Generate DOB (age between 22-35)
        age = random.randint(22, 35)
        dob = datetime.now() - timedelta(days=age*365 + random.randint(0, 365))
        dob_str = dob.strftime('%Y-%m-%d')
        
        # Placeholder image URLs (using placeholder services)
        # In real scenario, these would be actual image URLs
        profile_pic_url = f"https://i.pravatar.cc/150?img={i}"
        signature_url = f"https://via.placeholder.com/250x80/ffffff/000000?text=Signature+{i}"
        
        candidates.append({
            'Application No': app_no,
            'Name': name,
            'Post': post,
            'DOB': dob_str,
            'Profile Picture URL': profile_pic_url,
            'Signature URL': signature_url
        })
    
    return candidates


def create_excel_file(filename='sample_candidates.xlsx'):
    """
    Create an Excel file with sample candidate data.
    
    Args:
        filename: Output filename for the Excel file
    """
    # Generate sample data
    candidates = generate_sample_data()
    
    # Create DataFrame
    df = pd.DataFrame(candidates)
    
    # Write to Excel
    df.to_excel(filename, index=False, engine='openpyxl')
    
    print(f"✓ Sample Excel file created: {filename}")
    print(f"  Contains {len(candidates)} sample candidates")
    print(f"\n  Columns:")
    for col in df.columns:
        print(f"    - {col}")
    
    return filename


def create_large_dataset(num_records=150, filename='large_candidates.xlsx'):
    """
    Create a larger dataset for stress testing.
    
    Args:
        num_records: Number of candidate records to generate
        filename: Output filename
    """
    # Sample data pools
    first_names = [
        'Rahul', 'Priya', 'Amit', 'Sneha', 'Vikram', 'Anjali', 'Rajesh', 'Kavita',
        'Suresh', 'Meera', 'Arun', 'Deepa', 'Kiran', 'Neha', 'Sanjay', 'Pooja',
        'Manoj', 'Rekha', 'Vijay', 'Sunita', 'Ravi', 'Anita', 'Prakash', 'Geeta',
        'Dinesh', 'Lakshmi', 'Gopal', 'Usha', 'Mohan', 'Radha', 'Krishna', 'Sita',
        'Arjun', 'Divya', 'Ashok', 'Kamala', 'Ramesh', 'Savita', 'Naresh', 'Pushpa'
    ]
    
    last_names = [
        'Sharma', 'Patel', 'Kumar', 'Singh', 'Verma', 'Gupta', 'Joshi', 'Rao',
        'Reddy', 'Nair', 'Menon', 'Das', 'Mehta', 'Shah', 'Iyer', 'Chopra',
        'Mishra', 'Agarwal', 'Pandey', 'Tiwari', 'Chauhan', 'Yadav', 'Saxena', 'Kapoor'
    ]
    
    posts = [
        'Junior Engineer', 'Senior Engineer', 'Assistant Manager', 'Data Analyst',
        'Software Developer', 'System Administrator', 'Network Engineer',
        'Database Administrator', 'Technical Officer', 'Project Coordinator',
        'Quality Analyst', 'DevOps Engineer', 'Security Analyst', 'Cloud Engineer',
        'Full Stack Developer', 'Frontend Developer', 'Backend Developer'
    ]
    
    candidates = []
    
    for i in range(1, num_records + 1):
        app_no = f'APP{2024}{i:05d}'
        name = f"{random.choice(first_names)} {random.choice(last_names)}"
        post = random.choice(posts)
        
        age = random.randint(22, 45)
        dob = datetime.now() - timedelta(days=age*365 + random.randint(0, 365))
        dob_str = dob.strftime('%Y-%m-%d')
        
        profile_pic_url = f"https://i.pravatar.cc/150?img={i % 70}"
        signature_url = f"https://via.placeholder.com/250x80/ffffff/000000?text=Sign"
        
        candidates.append({
            'Application No': app_no,
            'Name': name,
            'Post': post,
            'DOB': dob_str,
            'Profile Picture URL': profile_pic_url,
            'Signature URL': signature_url
        })
    
    df = pd.DataFrame(candidates)
    df.to_excel(filename, index=False, engine='openpyxl')
    
    print(f"✓ Large dataset created: {filename}")
    print(f"  Contains {num_records} candidate records")
    
    return filename


# ============================================
# Main Script
# ============================================

if __name__ == '__main__':
    print("=" * 50)
    print("Sample Data Generator")
    print("=" * 50)
    
    # Create sample Excel file with 20 records
    create_excel_file('sample_candidates.xlsx')
    
    print("\n" + "-" * 50)
    
    # Also create a larger dataset for stress testing
    create_large_dataset(150, 'large_candidates.xlsx')
    
    print("\n" + "=" * 50)
    print("Files created successfully!")
    print("\nYou can upload these files through the Admin Panel:")
    print("  http://127.0.0.1:5000/admin")
    print("=" * 50)
