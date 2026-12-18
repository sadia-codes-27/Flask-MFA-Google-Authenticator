Zero-Dependency Two-Factor Authentication (2FA) Web App

Topic: Self-Contained Multi-Factor Authentication (MFA) Security System
Author: Sadia Akter
Tech Stack: Python, Flask, SQLite, HTML/CSS
Live Demo: https://sadiaakter26.pythonanywhere.com

Project Overview
Completed in December 2026, this project is a lightweight, full-stack web application built with Python and Flask that implements a self-contained Two-Factor Authentication (2FA) system. Unlike traditional MFA implementations that rely on third-party apps (such as Google Authenticator), external SMS gateways, or heavy external libraries (pyotp, qrcode), this application uses a zero-external-dependency architecture to handle user registration, secure session management, and in-app 6-digit OTP verification natively.

Note: For demonstration and evaluation purposes, the generated 6-digit OTP is displayed directly on the verification screen to simulate an instant, external-app-free workflow.

Key Features & Security Architecture
1. Zero External Dependencies: Built purely using Python's built-in standard libraries (sqlite3, random, datetime, os) and Flask, eliminating reliance on third-party authenticator apps.
2. Two-Step Registration & Login: Combines traditional email/password authentication with a mandatory 6-digit One-Time Password (OTP) verification step.
3. Protected Session Routing: Uses server-side Flask sessions to prevent unauthorized users from accessing the dashboard without completing both authentication steps.
4. Real-Time Login History Tracking: Automatically records and displays recent login timestamps for each user in a SQLite database.

How to Run Locally
1. Install Flask: pip install flask
2. Run the application: python App.py
3. Open your browser and visit: http://127.0.0.1:5000
