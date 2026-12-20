
from flask import Flask, request, jsonify, render_template, session, redirect
from flask_pymongo import PyMongo
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv
from bson.objectid import ObjectId
from pymongo.errors import PyMongoError
import os

# Load environment variables
load_dotenv()

app = Flask(__name__)

# Security configuration
app.secret_key = os.getenv("SECRET_KEY")

if not app.secret_key:
    raise RuntimeError("SECRET_KEY missing in .env file")

app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = os.getenv("COOKIE_SECURE", "false").lower() == "true"
app.config["PERMANENT_SESSION_LIFETIME"] = 60 * 60 * 24 * 7

# MongoDB configuration
mongo_uri = os.getenv("MONGO_URI")

if not mongo_uri:
    raise RuntimeError("MONGO_URI missing in .env file")

app.config["MONGO_URI"] = mongo_uri

mongo = PyMongo(app)
users = mongo.db.users


# HOME PAGE
@app.route("/")
def home():
    return render_template("index.html")


# REGISTER PAGE
@app.route("/register")
def register_page():
    return render_template("register.html")


# LOGIN PAGE
@app.route("/login")
def login_page():
    if "user_id" in session:
        return redirect("/dashboard")

    return render_template("login.html")


# DASHBOARD
@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect("/login")

    return render_template("dashboard.html")


# REGISTER API
@app.route("/api/register", methods=["POST"])
def register():

    try:
        data = request.get_json(silent=True) or {}

        full_name = str(data.get("fullName") or "").strip()
        business_name = str(data.get("businessName") or "").strip()
        business_type = str(data.get("businessType") or "").strip()
        email = str(data.get("email") or "").strip().lower()
        mobile = str(data.get("mobile") or "").strip()
        password = data.get("password") or ""

        # Required field validation
        if not full_name or not business_name or not email or not password:
            return jsonify({
                "success": False,
                "message": "Please fill all required fields."
            }), 400

        if len(full_name) > 100 or len(business_name) > 150:
            return jsonify({
                "success": False,
                "message": "Name or business name is too long."
            }), 400

        if len(email) > 254 or "@" not in email:
            return jsonify({
                "success": False,
                "message": "Enter a valid email address."
            }), 400

        if len(password) < 6:
            return jsonify({
                "success": False,
                "message": "Password must contain at least 6 characters."
            }), 400

        # Check duplicate email
        if users.find_one({"email": email}):
            return jsonify({
                "success": False,
                "message": "Email already exists. Please login."
            }), 409

        # Hash password
        hashed_password = generate_password_hash(password)

        # Save user in MongoDB
        user_data = {
            "fullName": full_name,
            "businessName": business_name,
            "businessType": business_type,
            "email": email,
            "mobile": mobile,
            "password": hashed_password
        }

        users.insert_one(user_data)

        return jsonify({
            "success": True,
            "message": "Registration successful. Please login."
        }), 201

    except PyMongoError:
        app.logger.exception("MongoDB registration error")

        return jsonify({
            "success": False,
            "message": "Database error. Please try again later."
        }), 500

    except Exception:
        app.logger.exception("Registration error")

        return jsonify({
            "success": False,
            "message": "Something went wrong. Please try again."
        }), 500


# LOGIN API
@app.route("/api/login", methods=["POST"])
def login():

    try:
        data = request.get_json(silent=True) or {}

        email = str(data.get("email") or "").strip().lower()
        password = data.get("password") or ""

        if not email or not password:
            return jsonify({
                "success": False,
                "message": "Email and password are required."
            }), 400

        # Find user in MongoDB
        user = users.find_one({"email": email})

        if not user:
            return jsonify({
                "success": False,
                "message": "Invalid email or password."
            }), 401

        # Verify password
        if not check_password_hash(user["password"], password):
            return jsonify({
                "success": False,
                "message": "Invalid email or password."
            }), 401

        # Create login session
        session.clear()
        session.permanent = True

        session["user_id"] = str(user["_id"])
        session["email"] = user["email"]
        session["fullName"] = user.get("fullName", "")

        return jsonify({
            "success": True,
            "message": "Login successful.",
            "user": {
                "fullName": user.get("fullName", ""),
                "email": user["email"]
            }
        }), 200

    except PyMongoError:
        app.logger.exception("MongoDB login error")

        return jsonify({
            "success": False,
            "message": "Database connection error. Please try again."
        }), 500

    except Exception:
        app.logger.exception("Login error")

        return jsonify({
            "success": False,
            "message": "Something went wrong. Please try again."
        }), 500


# SESSION CHECK API
@app.route("/api/session", methods=["GET"])
def check_session():

    if "user_id" not in session:
        return jsonify({
            "loggedIn": False
        }), 200

    return jsonify({
        "loggedIn": True,
        "user": {
            "fullName": session.get("fullName", ""),
            "email": session.get("email", "")
        }
    }), 200


# LOGOUT
@app.route("/logout")
def logout():

    session.clear()

    return redirect("/login")


# RUN APPLICATION
if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
