# 🎫 Admit Card Verification System

A complete Python-based web application for verifying admit cards using QR codes. Built with Flask, SQLite, and HTML5 QR scanning.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-3.0-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## 📋 Features

- ✅ **QR Code Scanning** - Real-time QR code scanning using device camera
- ✅ **Manual Verification** - Enter Application Number manually
- ✅ **Excel Import** - Upload Excel files to bulk import candidate data
- ✅ **Automatic QR Generation** - QR codes generated automatically for each candidate
- ✅ **Clean UI** - Professional, responsive design for verification desks
- ✅ **Admin Panel** - Manage candidates and upload data
- ✅ **SQLite Database** - Lightweight, no external database required
- ✅ **150+ Records Support** - Tested with large datasets

## 🖼️ Screenshots

### Scanner Interface
- Camera-based QR code scanning
- Manual Application Number entry
- Real-time verification results
- Candidate photo and signature display

### Admin Panel
- Upload Excel files
- View all candidates
- Search and filter records
- Regenerate QR codes

## 📁 Project Structure

```
QR-Gen/
├── app.py                    # Main Flask application
├── database.py               # Database operations module
├── qr_generator.py           # QR code generation module
├── create_sample_data.py     # Sample data generator script
├── requirements.txt          # Python dependencies
├── README.md                 # This file
│
├── templates/                # HTML templates
│   ├── index.html           # Scanner/verification page
│   └── admin.html           # Admin panel page
│
├── static/                   # Static files
│   └── qr_codes/            # Generated QR code images
│
├── uploads/                  # Temporary upload folder
│
└── admit_cards.db           # SQLite database (auto-created)
```

## 🗄️ Database Schema

```sql
CREATE TABLE candidates (
    application_no TEXT PRIMARY KEY,    -- Unique application number
    name TEXT NOT NULL,                 -- Candidate's full name
    post TEXT NOT NULL,                 -- Post/position applied for
    dob TEXT NOT NULL,                  -- Date of birth
    profile_pic_url TEXT,               -- URL to profile picture
    signature_url TEXT,                 -- URL to signature image
    created_at TIMESTAMP,               -- Record creation time
    updated_at TIMESTAMP                -- Last update time
);
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Webcam (for QR scanning)

### Installation

1. **Clone or download the project**
   ```bash
   cd QR-Gen
   ```

2. **Create a virtual environment (recommended)**
   ```bash
   python -m venv venv
   
   # On Windows:
   venv\Scripts\activate
   
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Generate sample data (optional)**
   ```bash
   python create_sample_data.py
   ```
   This creates `sample_candidates.xlsx` with 20 test records.

5. **Run the application**
   ```bash
   python app.py
   ```

6. **Open in browser**
   - Scanner Interface: http://127.0.0.1:5000/
   - Admin Panel: http://127.0.0.1:5000/admin

## 📊 Excel File Format

Your Excel file must have these columns:

| Column Name | Description | Required |
|-------------|-------------|----------|
| Application No | Unique identifier | ✅ Yes |
| Name | Candidate's full name | ✅ Yes |
| Post | Position applied for | ✅ Yes |
| DOB | Date of birth | ✅ Yes |
| Profile Picture URL | URL to photo | ❌ No |
| Signature URL | URL to signature | ❌ No |

### Sample Excel Data

| Application No | Name | Post | DOB | Profile Picture URL | Signature URL |
|----------------|------|------|-----|---------------------|---------------|
| APP20240001 | Rahul Sharma | Junior Engineer | 1995-05-15 | https://example.com/photo1.jpg | https://example.com/sign1.jpg |
| APP20240002 | Priya Patel | Data Analyst | 1998-08-22 | https://example.com/photo2.jpg | https://example.com/sign2.jpg |

## 🔧 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Scanner interface |
| `/admin` | GET | Admin panel |
| `/upload` | POST | Upload Excel file |
| `/api/verify/<app_no>` | GET | Verify candidate by Application No |
| `/api/candidates` | GET | List all candidates |
| `/api/generate-qr/<app_no>` | GET | Generate QR for single candidate |
| `/api/generate-all-qr` | GET | Generate QR for all candidates |

### API Response Format

**Success Response:**
```json
{
    "success": true,
    "message": "Candidate verified successfully!",
    "data": {
        "application_no": "APP20240001",
        "name": "Rahul Sharma",
        "post": "Junior Engineer",
        "dob": "1995-05-15",
        "profile_pic_url": "https://example.com/photo.jpg",
        "signature_url": "https://example.com/sign.jpg"
    }
}
```

**Error Response:**
```json
{
    "success": false,
    "message": "No record found for Application No: APP99999",
    "data": null
}
```

## 🎯 Usage Instructions

### For Verification Staff

1. Open the Scanner Interface at http://127.0.0.1:5000/
2. Allow camera access when prompted
3. Hold the candidate's QR code in front of the camera
4. Wait for automatic scan (you'll hear a beep)
5. Verify the displayed information matches the candidate
6. Look for the green "Verified" badge

### For Admin

1. Open Admin Panel at http://127.0.0.1:5000/admin
2. Upload Excel file with candidate data
3. Wait for import to complete
4. QR codes are generated automatically
5. View and search candidates in the table
6. Download QR codes from `static/qr_codes/` folder

## 🔐 Security Considerations

- Change the `secret_key` in `app.py` before production use
- Set `debug=False` in production
- Use HTTPS in production
- QR codes only contain Application Numbers (not sensitive data)
- Validate all input data

## 🐛 Troubleshooting

### Camera not working
- Ensure you've allowed camera access in the browser
- Try using Chrome or Firefox (best HTML5 support)
- Check if another app is using the camera

### Excel upload fails
- Ensure file is .xlsx or .xls format
- Check column names match exactly
- Ensure Application No is unique

### QR code not scanning
- Ensure good lighting
- Hold QR code steady
- Make sure QR code is not damaged

## 📦 Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| Flask | 3.0.0 | Web framework |
| pandas | 2.1.4 | Excel processing |
| openpyxl | 3.1.2 | XLSX file support |
| qrcode | 7.4.2 | QR code generation |
| Pillow | 10.1.0 | Image processing |

## 🎨 Frontend Libraries

- **html5-qrcode** - QR code scanning (CDN)
- **Google Fonts (Roboto)** - Typography (CDN)

## 📄 License

This project is open source and available under the MIT License.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📞 Support

If you encounter any issues, please:
1. Check the Troubleshooting section
2. Review the console for error messages
3. Create an issue with detailed description

---

**Built with ❤️ for Examination Centers**
