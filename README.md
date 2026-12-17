# Multi-Factor Authentication (MFA) Web App with Google Authenticator

Topic: Two-Factor Authentication (2FA / TOTP) Security System  
Author: Sadia Akter  
Tech Stack: Python, Flask, PyOTP, QRCode, HTML/CSS

## Project Overview

Completed in December 2026, this project is a full-stack web application built with Python and Flask that implements Time-based One-Time Password (TOTP) Multi-Factor Authentication. It demonstrates how modern web platforms protect user accounts beyond standard passwords by integrating with the Google Authenticator mobile app.

## Key Features & Security Architecture

- Two-Step Registration & Login: Combines traditional username/password authentication with a mandatory 6-digit TOTP verification step.
- Dynamic Secret Key & QR Code Generation: Generates a unique Base32 secret key and renders an inline SVG QR code for each user using pyotp and qrcode.
- Time-Synchronized Verification: Validates 6-digit codes that refresh every 30 seconds, including time-window tolerance to prevent clock-drift errors.
- Protected Session Routing: Prevents unauthorized users from accessing the dashboard without completing both authentication factors.

## How to Run Locally

1. Install the required dependencies:
   pip install -r requirements.txt

2. Run the Flask application:
   python app.py

3. Open your browser and visit:
   http://127.0.0.1:5000
