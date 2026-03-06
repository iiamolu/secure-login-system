# Secure Login System (Flask)
A secure login and authentication system built with Flask demonstrating password hashing, session management, and protected routes.

## Project Overview

This project is a secure login and authentication system built using Flask. It allows users to register accounts, log in securely, and access protected pages using session-based authentication.

The project was created as part of my DevOps Engineer internship under Webbertech Technologies LLC to explore backend security concepts such as password hashing, authentication, and rate limiting.

## Features

- User registration
- Secure login and logout
- Password hashing using Bcrypt
- Session-based authentication
- Protected dashboard route
- Rate limiting on login attempts
- Logging of security events

## Security Features

- Passwords are hashed using Bcrypt before being stored
- Session authentication prevents unauthorized dashboard access
- Login rate limiting helps protect against brute force attacks
- Security logs record authentication activity

## Tech Stack

- Python
- Flask
- Flask-Bcrypt
- Flask-Limiter
- SQLAlchemy
- Jinja2
- HTML/CSS

## Project Structure

secure-login-system/
```
│
├── app.py
├── requirements.txt
├── .gitignore
│
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   └── dashboard.html
│
├── static/
│   └── styles.css
│
└── instance/
```

## Installation

Clone the repository:

git clone https://github.com/iiamolu/secure-login-system.git

Navigate to the project folder:

cd secure-login-system

Create a virtual environment:

python3 -m venv venv

Activate the environment:

source venv/bin/activate

Install dependencies:

pip install -r requirements.txt

Run the application:

python3 app.py

Then open:
http://127.0.0.1:5000

## Article

Read the full development walkthrough:

https://medium.com/@njokuol/how-i-built-a-secure-login-system-in-flask-a-beginners-guide-to-web-security-87ff6ae0484d

## Author

Oluchi Njoku  
Computer Science Major | Cybersecurity Minor  
Kean University
