print("APP FILE IS RUNNING")

from flask import Flask, render_template, redirect, url_for, request, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from flask_bcrypt import Bcrypt

import os
from dotenv import load_dotenv

from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

from flask import make_response

import logging
from logging.handlers import RotatingFileHandler
from datetime import datetime


app = Flask(__name__)

load_dotenv()

# Rate limiter uses the client IP address by default
limiter = Limiter(
    key_func=get_remote_address,
    app=app,
    default_limits=[]
)



# SECURITY: Secret key is used to protect sessions + flash messages
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-fallback-key")

def setup_security_logging(app):
    handler = RotatingFileHandler("security.log", maxBytes=200000, backupCount=3)
    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(message)s"
    )
    handler.setFormatter(formatter)
    handler.setLevel(logging.INFO)

    # Avoid adding handlers multiple times (Flask reload can duplicate logs)
    if not any(isinstance(h, RotatingFileHandler) for h in app.logger.handlers):
        app.logger.addHandler(handler)

    app.logger.setLevel(logging.INFO)

setup_security_logging(app)

# SQLite database file will be created automatically
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///users.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)
bcrypt = Bcrypt(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"  # where to send users if not logged in


class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password")

        if len(password) < 12:
            flash("Password must be at least 12 characters.", "danger")
            return redirect(url_for("register"))

        # Basic validation
        if not email or not password:
            flash("Email and password are required.", "danger")
            return redirect(url_for("register"))

        # Check if email already exists
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash("That email is already registered. Please log in.", "warning")
            return redirect(url_for("login"))

        # Hash password (NEVER store plain text passwords)
        hashed = bcrypt.generate_password_hash(password).decode("utf-8")

        new_user = User(email=email, password_hash=hashed)
        db.session.add(new_user)
        db.session.commit()

        flash("Account created! You can log in now.", "success")
        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
@limiter.limit("5 per minute", methods=["POST"])
def login():

    rate_limited = request.args.get("rate_limited")

    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        user = User.query.filter_by(email=email).first()
        if not user:
            app.logger.info(f"LOGIN FAIL | email={email} | ip={request.remote_addr}")
            flash("Invalid email or password.", "danger")
            return redirect(url_for("login"))

        # Verify password against stored hash
        if bcrypt.check_password_hash(user.password_hash, password):
            login_user(user)
            app.logger.info(f"LOGIN SUCCESS | email={email} | ip={request.remote_addr}")
            flash("Logged in successfully!", "success")
            return redirect(url_for("dashboard"))

        flash("Invalid email or password.", "danger")
        return redirect(url_for("login"))

    return render_template("login.html", rate_limited=rate_limited)



@app.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html")


@app.route("/logout")
@login_required
def logout():
    app.logger.info(f"LOGOUT | email={current_user.email} | ip={request.remote_addr}")
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("index"))

@app.errorhandler(429)
def ratelimit_handler(e):
    app.logger.warning(f"RATE LIMITED | path={request.path} | ip={request.remote_addr}")
    return redirect(url_for("login", rate_limited=1))




if __name__ == "__main__":
    with app.app_context():
        db.create_all()

    app.run(debug=False)