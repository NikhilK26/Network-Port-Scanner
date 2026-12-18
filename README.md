Network Port Scanner

A Python-based web application for scanning network ports, identifying open and closed ports, managing scan history, and generating downloadable scan reports.

Features

- User registration and login
- Secure password hashing
- IP address and port range validation
- TCP port scanning using Python socket programming
- Real-time scan results
- Dashboard with scan statistics
- User-specific scan history
- Delete individual scan records
- Export scan reports in CSV and PDF formats
- Protected application routes

Technology Stack

Component| Technology
Frontend| HTML, CSS, JavaScript, Bootstrap
Backend| Python, Flask
Database| SQLite
ORM| Flask-SQLAlchemy
Authentication| Flask-Login
Port Scanning| Python Socket Programming
PDF Reports| ReportLab

Installation and Setup

1. Clone the repository

git clone https://github.com/NikhilK26/Network-Port-Scanner.git
cd Network-Port-Scanner

2. Create a virtual environment

python -m venv venv

3. Activate the virtual environment

Windows PowerShell:

.\venv\Scripts\Activate.ps1

4. Install dependencies

pip install -r requirements.txt

5. Configure the secret key

Generate a secure key:

python -c "import secrets; print(secrets.token_hex(32))"

Set it in PowerShell:

$env:SECRET_KEY="YOUR_GENERATED_SECRET_KEY"

6. Run the application

python run.py

Open your browser:

http://127.0.0.1:5000

Project Structure

Network-Port-Scanner/
│
├── app/
│   ├── models/
│   ├── routes/
│   ├── scanner/
│   ├── static/
│   ├── templates/
│   └── __init__.py
│
├── instance/
├── tests/
├── config.py
├── run.py
├── requirements.txt
└── .gitignore

Security and Responsible Usage

This application should only be used to scan your own devices, systems, or networks for which you have explicit authorization.

Do not scan public or third-party systems without permission.

Future Scope

- Advanced network scanning techniques
- Service and version detection
- Network vulnerability assessment
- Improved scan visualization
- Advanced reporting and analytics

License

This project is developed for educational purposes.