import time
import eventlet
eventlet.monkey_patch()  # Ensure compatibility with eventlet
import eventlet.wsgi
import os
import requests
from datetime import datetime, timezone , timedelta 
import uuid
import bcrypt  # Add bcrypt for password hashing
from flask import Flask, jsonify, request, send_from_directory , current_app
from flask_cors import CORS
from flask_jwt_extended import JWTManager  # Import create_access_token
from flask_jwt_extended import (create_access_token, decode_token, get_jwt, get_jwt_identity,
                                jwt_required)
from flask_socketio import SocketIO,join_room, emit , disconnect  # Import SocketIO
from flask_sqlalchemy import SQLAlchemy
from random import randint
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import joinedload
from werkzeug.utils import secure_filename
from sqlalchemy import func  # Import func for aggregation
import math  # Import math for distance calculation
import json  # Import json for loading station data

from sib_api_v3_sdk import ApiClient, Configuration
from sib_api_v3_sdk.api.transactional_emails_api import TransactionalEmailsApi
from sib_api_v3_sdk.models import SendSmtpEmail

from utils.trash_manager import TrashManager  # Import the TrashManager class
from math import radians, cos, sin, sqrt, atan2, asin

# Initialize the Flask app
app = Flask(__name__)

SENDINBLUE_API_KEY = os.environ.get("SENDINBLUE_API_KEY", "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")

configuration = Configuration()
configuration.api_key['api-key'] = SENDINBLUE_API_KEY
api_instance = TransactionalEmailsApi(ApiClient(configuration))

SENDER_EMAIL = "ecomarketwebsite2@gmail.com"
SENDER_NAME = "UIRS System"
OTP_EXPIRY_MINUTES = 5

CORS(app, resources={r"/*": {"origins": "*"}})  # Allow all origins
#FCM server key 
FCM_SERVER_KEY = os.getenv("")
# Ensure the instance folder exists
#INSTANCE_FOLDER = os.path.join(os.getcwd(), 'instance')
#os.makedirs(INSTANCE_FOLDER, exist_ok=True)

#avatar_folder
AVATAR_FOLDER = os.path.join(os.getcwd(), 'avatars')
os.makedirs(AVATAR_FOLDER, exist_ok=True)
app.config['Avatar_Folder'] = AVATAR_FOLDER

# Set the SQLite database URI
#db_path = os.path.join(INSTANCE_FOLDER, 'UIRS.db')
#app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'

# Add PostgreSQL URI
app.config['SQLALCHEMY_DATABASE_URI'] = "postgresql://postgres:Rogerskie%401234@localhost:5432/uirs"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
# Secret key for JWT
app.config['SECRET_KEY'] = 'Rogerskie@1234'
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(minutes=15)
app.config['JWT_REFRESH_TOKEN_EXPIRES'] = timedelta(days=30)

# Upload folder configuration
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)  # Create folder if not exists
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

#Validate the upload folder
Validate_id = 'IDS'
os.makedirs(Validate_id, exist_ok=True)  # Create IDS folder if not exists
app.config['Validate_id'] = Validate_id

# Create subfolders inside IDS for each image type
FRONT_ID_FOLDER = os.path.join(Validate_id, 'front_id')
BACK_ID_FOLDER = os.path.join(Validate_id, 'back_id')
SELFIE_ID_FOLDER = os.path.join(Validate_id, 'selfie_with_id')
os.makedirs(FRONT_ID_FOLDER, exist_ok=True)
os.makedirs(BACK_ID_FOLDER, exist_ok=True)
os.makedirs(SELFIE_ID_FOLDER, exist_ok=True)
app.config['FRONT_ID_FOLDER'] = FRONT_ID_FOLDER
app.config['BACK_ID_FOLDER'] = BACK_ID_FOLDER
app.config['SELFIE_ID_FOLDER'] = SELFIE_ID_FOLDER

# Define a base IP variable 
#BASE_IP = "192.168.254.194:5000"
BASE_IP = "uirs.duckdns.org"



# Initialize the SQLAlchemy object
db = SQLAlchemy(app)
# Initialize JWT
jwt = JWTManager(app)
# Initialize SocketIO
socketio = SocketIO(app, cors_allowed_origins="*", async_mode="eventlet")  # Use eventlet for better WebSocket support
# Initialize TrashManager
trash_manager = TrashManager(db)

# handle multiple incidents reports 
import firebase_admin
from firebase_admin import credentials, messaging

if not firebase_admin._apps:  # prevents duplicate init
    cred = credentials.Certificate("../backend/uirs-v4-722f2-firebase-adminsdk-fbsvc-3412e0d19d.json")
    firebase_admin.initialize_app(cred)

# Define the Stations model
class Stations(db.Model):
    id = db.Column(db.Integer, primary_key=True , autoincrement=True)
    station_id = db.Column(db.String(50), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    address = db.Column(db.String(200), nullable=False)
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    type = db.Column(db.String(50), nullable=False)
    contact = db.Column(db.String(100), nullable=True)
    facebook = db.Column(db.String(200), nullable=True)

class Reports(db.Model):
    id = db.Column(db.Integer, primary_key=True , autoincrement=True)
    incident_id = db.Column(
        db.Integer,
        db.ForeignKey("incidents.id", ondelete="CASCADE"),
        nullable=False
    )
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    contactInfo = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(200), nullable=False)
    processed_location = db.Column(db.String(200), nullable=True)
    incidentTime = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)
    media = db.Column(db.Text, nullable=True)  # comma-separated media paths
    linked_incidents = db.Column(db.Text, nullable=True)  # comma-separated incident IDs
    is_deleted = db.Column(db.Boolean, default=False)
    reported_at = db.Column(db.DateTime, default=db.func.current_timestamp())

    # New field
    subType = db.Column(db.String(100), nullable=True)
    # Patient info
    isConscious = db.Column(db.Boolean, nullable=True)
    patientName = db.Column(db.String(100), nullable=True)
    patientAge = db.Column(db.String(10), nullable=True)
    patientGender = db.Column(db.String(10), nullable=True)

    # Relationships
    user = db.relationship("Users", backref=db.backref("reports", lazy=True))
    incident = db.relationship(
        "Incidents",
        backref=db.backref("reports", lazy=True, cascade="all, delete-orphan"),
        passive_deletes=True
    )

class Incidents(db.Model):
    id = db.Column(db.Integer, primary_key=True , autoincrement=True)
    incidentType = db.Column(db.String(100), nullable=False)
    subType = db.Column(db.String(100), nullable=True)
    processed_location = db.Column(db.String(200), nullable=True)
    location = db.Column(db.String(200), nullable=False)
    incidentDescription = db.Column(db.Text, nullable=True)
    incidentTime = db.Column(db.String(100), nullable=False)
    contactInfo = db.Column(db.String(100), nullable=False)
    media = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    is_trashed = db.Column(db.Boolean, default=False)
    status = db.Column(db.String(20), default="alert")

    # Patient info
    isConscious = db.Column(db.Boolean, nullable=True)
    patientName = db.Column(db.String(100), nullable=True)
    patientAge = db.Column(db.String(10), nullable=True)
    patientGender = db.Column(db.String(10), nullable=True)

    validated = db.Column(db.Boolean, default=False)
    adminRemarks = db.Column(db.Text, nullable=True)

    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    user = db.relationship("Users", backref=db.backref("incidents", lazy=True))

class IncidentStations(db.Model):
    id = db.Column(db.Integer, primary_key=True , autoincrement=True)
    incident_id = db.Column(
        db.Integer,
        db.ForeignKey("incidents.id", ondelete="CASCADE"),
        nullable=False
    )
    station_id = db.Column(db.Integer, db.ForeignKey("stations.id"), nullable=False)
    status = db.Column(db.String(20), default="unassigned")  
    # Values: unassigned, pending, ongoing, done
    acceptDecline = db.Column(db.String(20), default="none")
    # Values: none, accepted, declined
    remarks = db.Column(db.Text, nullable=True)

    incident = db.relationship(
        "Incidents",
        backref=db.backref("stations", lazy=True, cascade="all, delete-orphan"),
        passive_deletes=True
    )
    station = db.relationship(
        "Stations",
        backref=db.backref("incidents", lazy=True)
    )

class IncidentResponders(db.Model):
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    incident_id = db.Column(
        db.Integer,
        db.ForeignKey('incidents.id', ondelete="CASCADE"),
        nullable=False
    )
    responder_id = db.Column(
        db.Integer,
        db.ForeignKey('users.id', ondelete="CASCADE"),
        nullable=False
    )

    # Status of responder during the incident lifecycle
    status = db.Column(db.String(20), default="pending")
    # Values: pending, incoming, ongoing, done

    assigned_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    completed_at = db.Column(db.DateTime, nullable=True)
    updated_at = db.Column(
        db.DateTime,
        default=db.func.current_timestamp(),
        onupdate=db.func.current_timestamp()
    )

    # Relationships
    incident = db.relationship(
        "Incidents",
        backref=db.backref("incident_responders", lazy=True, cascade="all, delete-orphan")
    )
    responder = db.relationship(
        "Users",
        backref=db.backref("incident_responses", lazy=True)
    )

class ResponderAssignments(db.Model):
    id = db.Column(db.Integer, primary_key=True , autoincrement=True)
    responder_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False
    )
    incident_id = db.Column(
        db.Integer,
        db.ForeignKey("incidents.id", ondelete="CASCADE"),
        nullable=False
    )

    # Assignment tracking
    assignment_status = db.Column(db.String(20), default="assigned")
    # Values: assigned, unassigned

    # Responder operational state
    responder_status = db.Column(db.String(20), default="pending")
    # Values: pending, incoming, ongoing, done

    assigned_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    updated_at = db.Column(
        db.DateTime,
        default=db.func.current_timestamp(),
        onupdate=db.func.current_timestamp()
    )
    unassigned_at = db.Column(db.DateTime, nullable=True)

    # Relationships
    responder = db.relationship(
        "Users",
        backref=db.backref("live_assignments", lazy=True, cascade="all, delete-orphan")
    )
    incident = db.relationship(
        "Incidents",
        backref=db.backref("active_assignments", lazy=True, cascade="all, delete-orphan")
    )

class RefreshToken(db.Model):
    id = db.Column(db.Integer, primary_key=True , autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    token = db.Column(db.String(200), nullable=False, unique=True)
    expires_at = db.Column(db.DateTime, nullable=False)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
# Define the User model
class Users(db.Model):
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)  # SERIAL in Postgres
    # Basic info
    lastName = db.Column(db.String(50), nullable=False)
    firstName = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    phone = db.Column(db.String(20), unique=True, nullable=False)
    age = db.Column(db.Integer, nullable=True)
    avatar = db.Column(db.String(200), nullable=True)
    
    # Authentication
    password_hash = db.Column(db.Text, nullable=False)
    
    # Role management
    role = db.Column(db.String(20), default='user')  
    # Values: "admin", "responder_head", "responder_personnel", "user"
    is_head= db.Column(db.Boolean, default=False)
    role_status = db.Column(db.String(20), default='none')  
    # Values: "none", "pending", "approved", "declined"
    
    # Station assignment
    station_id = db.Column(db.Integer, db.ForeignKey('stations.id'), nullable=True)
    station = db.relationship('Stations', backref='responders')
    
    # Validation and trash flag
    status = db.Column(db.String(20), default='inactive')  
    is_trashed = db.Column(db.Boolean, default=False)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    updated_at = db.Column(
        db.DateTime, 
        default=db.func.current_timestamp(),
        onupdate=db.func.current_timestamp()
    )
    
    # ID verification
    id_type = db.Column(db.String(50), nullable=True)
    id_number = db.Column(db.String(100), nullable=True)
    id_front_path = db.Column(db.String(200), nullable=True)
    id_back_path = db.Column(db.String(200), nullable=True)
    selfie_path = db.Column(db.String(200), nullable=True)

class ResponderLocation(db.Model):
    id = db.Column(db.Integer, primary_key=True , autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, unique=True)
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow)
    # Optional: relationship to access user from location
    user = db.relationship('Users', backref=db.backref('location', uselist=False))

class RoleRequests(db.Model):
    id = db.Column(db.Integer, primary_key=True , autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    station_id = db.Column(db.Integer, db.ForeignKey('stations.id'), nullable=False)
    role_requested = db.Column(db.String(20), nullable=False)  
    # Values: "responder_personnel", "responder_head"

    id_card_front = db.Column(db.String(200), nullable=False)
    id_card_back = db.Column(db.String(200), nullable=False)
    selfie_with_id = db.Column(db.String(200), nullable=False)
    status = db.Column(db.String(20), default='pending')  # pending, approved, rejected
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    updated_at = db.Column(db.DateTime, default=db.func.current_timestamp(), onupdate=db.func.current_timestamp())

    user = db.relationship('Users', backref=db.backref('role_requests', lazy=True))
    station = db.relationship('Stations', backref=db.backref('role_requests', lazy=True))

class Fcm_tokens(db.Model):
    id = db.Column(db.Integer, primary_key=True , autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    fcm_token = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    updated_at = db.Column(
        db.DateTime,
        default=db.func.current_timestamp(),
        onupdate=db.func.current_timestamp()
    )

    user = db.relationship('Users', backref=db.backref('fcm_tokens', lazy=True))

class OTPCodes(db.Model):
    id = db.Column(db.Integer, primary_key=True , autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable= True)
    contact_type = db.Column(db.String(20), nullable=False)  # "email" or "phone"
    contact = db.Column(db.String(100), nullable=False)
    otp = db.Column(db.String(6), nullable=False)
    expires_at = db.Column(db.DateTime, nullable=False)
    used = db.Column(db.Boolean, default=False)

    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    updated_at = db.Column(
        db.DateTime,
        default=db.func.current_timestamp(),
        onupdate=db.func.current_timestamp()
    )

@app.route("/test_pg")
def test_pg():
    return jsonify("Response is ok. this is for testing purposes")

# Serve static files
@app.route('/avatar/<filename>')
def get_avatar(filename):
    return send_from_directory(app.config['Avatar_Folder'], filename)

# Serve media files
@app.route('/uploads/<filename>')
def get_media(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

# first user creation
@app.route('/validate_id/<id_type>/<filename>')
def get_id_image(id_type, filename):
    folders = {
        "front_id": app.config['FRONT_ID_FOLDER'],
        "back_id": app.config['BACK_ID_FOLDER'],
        "selfie_with_id": app.config['SELFIE_ID_FOLDER'],
    }

    folder = folders.get(id_type)
    if not folder:
        abort(404)

    try:
        return send_from_directory(folder, filename)
    except FileNotFoundError:
        abort(404)

#request role change image path
@app.route('/validate_id/<filename>')
#@jwt_required()
def get_validate_id_image(filename):
    try:
        return send_from_directory(app.config['Validate_id'], filename)
    except FileNotFoundError:
        abort(404)

# Route 1: Send OTP
@app.route("/send-otp", methods=["POST"])
def send_otp():
    data = request.json
    contact_type = data.get("type", "email")
    contact = data.get("contact")

    if not contact:
        print("[LOG] Missing contact in request")
        return jsonify({"error": "Contact is required"}), 400

    # Find user
    user = Users.query.filter_by(email=contact).first()
    if not user:
        print(f"[LOG] User not found for contact: {contact}")
        return jsonify({"error": "User not found"}), 404

    # Generate OTP
    otp = str(randint(100000, 999999))
    expires_at = datetime.utcnow() + timedelta(minutes=OTP_EXPIRY_MINUTES)
    print(f"[LOG] Generated OTP {otp} for user_id {user.id}")

    # Fetch unused OTPs
    unused_otps = OTPCodes.query.filter_by(
        user_id=user.id,
        contact=contact,
        used=False
    ).order_by(OTPCodes.updated_at.asc()).all()
    print(f"[LOG] Found {len(unused_otps)} unused OTP(s) for user_id {user.id}")

    if len(unused_otps) >= 3:
        otp_record = unused_otps[0]
        otp_record.otp = otp
        otp_record.expires_at = expires_at
        otp_record.contact_type = contact_type
        otp_record.contact = contact
        db.session.commit()
        print(f"[LOG] Updated oldest OTP (id={otp_record.id}) for user_id {user.id}")
    else:
        otp_record = OTPCodes(
            user_id=user.id,
            contact_type=contact_type,
            contact=contact,
            otp=otp,
            expires_at=expires_at
        )
        db.session.add(otp_record)
        db.session.commit()
        print(f"[LOG] Created new OTP (id={otp_record.id}) for user_id {user.id}")

    # Send OTP via Sendinblue
    try:
        email = SendSmtpEmail(
            to=[{"email": contact}],
            sender={"name": SENDER_NAME, "email": SENDER_EMAIL},
            subject="Your OTP Code",
            html_content=f"<p>Your OTP is <b>{otp}</b>. It will expire in {OTP_EXPIRY_MINUTES} minutes.</p>"
        )
        api_instance.send_transac_email(email)
        print(f"[LOG] OTP email sent to {contact} for user_id {user.id}")
        return jsonify({"success": True, "message": f"OTP sent to {contact}"}), 200
    except Exception as e:
        print(f"[ERROR] Failed to send OTP to {contact} for user_id {user.id}: {e}")
        return jsonify({"success": False, "message": "Failed to send OTP"}), 500

@app.route("/send_register_otp", methods=["POST"])
def send_register_otp():
    data = request.json
    email = data.get("email")

    if not email:
        print("[LOG] Missing email in request")
        return jsonify({"error": "Email is required"}), 400

    # Generate OTP
    otp = str(randint(100000, 999999))
    expires_at = datetime.utcnow() + timedelta(minutes=5)
    print(f"[LOG] Generated OTP {otp} for email {email}")

    # Check existing unused OTPs
    existing_otps = OTPCodes.query.filter_by(
        contact=email,
        used=False
    ).order_by(OTPCodes.updated_at.asc()).all()

    if len(existing_otps) >= 3:
        otp_record = existing_otps[0]
        otp_record.otp = otp
        otp_record.expires_at = expires_at
        otp_record.contact_type = "email"
        otp_record.updated_at = datetime.utcnow()
        db.session.commit()
        print(f"[LOG] Updated oldest OTP (id={otp_record.id}) for {email}")
    else:
        otp_record = OTPCodes(
            user_id=None,
            contact_type="email",
            contact=email,
            otp=otp,
            expires_at=expires_at
        )
        db.session.add(otp_record)
        db.session.commit()
        print(f"[LOG] Created new OTP (id={otp_record.id}) for {email}")

    # Send OTP via Sendinblue
    try:
        email_obj = SendSmtpEmail(
            to=[{"email": email}],
            sender={"name": SENDER_NAME, "email": SENDER_EMAIL},
            subject="Your Verification Code",
            html_content=f"<p>Your OTP is <b>{otp}</b>. It will expire in 5 minutes.</p>"
        )
        api_instance.send_transac_email(email_obj)
        print(f"[LOG] OTP email sent to {email}")
        return jsonify({"success": True, "message": f"OTP sent to {email}"}), 200
    except Exception as e:
        print(f"[ERROR] Failed to send OTP to {email}: {e}")
        return jsonify({"success": False, "message": "Failed to send OTP"}), 500
# for updating email
@app.route("/verify_change_otp", methods=["POST"])
@jwt_required()
def verify_change_otp():
    current_user_id = get_jwt_identity()
    data = request.json
    userId = data.get("userId")
    otp_input = data.get("otp")
    new_contact = data.get("currentContact")
    contact_type = data.get("contactType")  # "email" or "phone"


    print("user Id",userId )
    print("Otp", otp_input)
    print("New contact" , new_contact)
    print("contact Type" , contact_type)

    if current_user_id == userId:
        return jsonify({"Error": False, "message": "Missing identity"}), 400
    if not otp_input or not new_contact or not contact_type:
        return jsonify({"success": False, "message": "Missing data"}), 400

    # Fetch the OTP record
    otp_record = OTPCodes.query.filter_by(
        user_id=current_user_id,
        contact=new_contact,
        contact_type=contact_type,
        used=False
    ).order_by(OTPCodes.created_at.desc()).first()

    if not otp_record:
        return jsonify({"success": False, "message": "OTP not found"}), 404

    if otp_record.expires_at < datetime.utcnow():
        return jsonify({"success": False, "message": "OTP expired"}), 400

    if otp_record.otp != otp_input:
        return jsonify({"success": False, "message": "Invalid OTP"}), 400

    # OTP is valid; update user contact
    user = Users.query.get(current_user_id)
    if contact_type == "email":
        user.email = new_contact
    elif contact_type == "phone":
        user.phone = new_contact

    # Mark OTP as used
    otp_record.used = True

    db.session.commit()

    return jsonify({"success": True, "message": f"{contact_type.capitalize()} updated successfully"}), 200

# for sending updating otp 
@app.route("/send_change_otp", methods=["POST"])
@jwt_required()
def send_change_otp():
    current_user_id = int(get_jwt_identity())
    data = request.json
    new_contact = data.get("contact")
    contact_type = data.get("contact_type")  # "email" or "phone"
    User_id = int(data.get("user_id"))

    print("\n=== SEND CHANGE OTP REQUEST ===")
    print("Current User ID:", current_user_id)
    print("Provided User ID:", User_id)
    print("New Contact:", new_contact)
    print("Contact Type:", contact_type)

    # Security check
    if current_user_id != User_id:
        print("[BLOCKED] Mismatch identity. Unauthorized OTP request.")
        return jsonify({"error": True, "message": "Identity Invalid"}), 403

    if not new_contact or contact_type not in ["email", "phone"]:
        print("[ERROR] Missing contact or invalid contact type.")
        return jsonify({"success": False, "message": "Contact and type required"}), 400

    # Check for existing user
    existing_user = None
    if contact_type == "email":
        existing_user = Users.query.filter_by(email=new_contact).first()
    else:
        existing_user = Users.query.filter_by(phone=new_contact).first()

    if existing_user:
        print(f"[ERROR] {contact_type.capitalize()} already used by another user.")
        return jsonify({"success": False, "message": f"{contact_type.capitalize()} already in use"}), 400

    # Generate OTP
    otp = str(randint(100000, 999999))
    expires_at = datetime.utcnow() + timedelta(minutes=OTP_EXPIRY_MINUTES)
    print(f"Generated OTP: {otp} | Expires At: {expires_at}")

    # Handle OTP reuse logic
    unused_otps = OTPCodes.query.filter_by(
        user_id=current_user_id,
        contact=new_contact,
        contact_type=contact_type,
        used=False
    ).order_by(OTPCodes.updated_at.asc()).all()

    if len(unused_otps) >= 3:
        otp_record = unused_otps[0]
        otp_record.otp = otp
        otp_record.expires_at = expires_at
        print("[INFO] Reused oldest unused OTP record.")
    else:
        otp_record = OTPCodes(
            user_id=current_user_id,
            contact_type=contact_type,
            contact=new_contact,
            otp=otp,
            expires_at=expires_at
        )
        db.session.add(otp_record)
        print("[INFO] Created new OTP record.")

    db.session.commit()
    print("[SUCCESS] OTP record saved to database.")

    # Send OTP
    try:
        if contact_type == "email":
            print(f"[INFO] Sending email OTP to: {new_contact}")
            email_obj = SendSmtpEmail(
                to=[{"email": new_contact}],
                sender={"name": SENDER_NAME, "email": SENDER_EMAIL},
                subject="Change Contact OTP",
                html_content=f"<p>Your OTP to change your {contact_type} to {new_contact} is <b>{otp}</b>. It expires in {OTP_EXPIRY_MINUTES} minutes.</p>"
            )
            api_instance.send_transac_email(email_obj)
            print("[SUCCESS] Email OTP sent successfully.")
        else:
            print(f"[INFO] SMS OTP sending not yet implemented for {new_contact}")

        print("=== OTP PROCESS COMPLETE ===\n")
        return jsonify({"success": True, "message": f"OTP sent to {new_contact}"}), 200

    except Exception as e:
        print(f"[ERROR] Failed to send OTP: {e}")
        return jsonify({"success": False, "message": "Failed to send OTP"}), 500

# Verify OTP
@app.route("/verify-otp", methods=["POST"])
def verify_otp():
    data = request.json
    contact = data.get("contact")
    otp_input = data.get("otp")

    if not contact or not otp_input:
        return jsonify({"success": False, "message": "Contact and OTP required"}), 400

    record = OTPCodes.query.filter_by(contact=contact, used=False).order_by(OTPCodes.created_at.desc()).first()
    if not record:
        return jsonify({"success": False, "message": "No OTP found"}), 400

    if datetime.utcnow() > record.expires_at:
        return jsonify({"success": False, "message": "OTP expired"}), 400

    if record.otp != otp_input:
        return jsonify({"success": False, "message": "Invalid OTP"}), 400

    record.used = True
    db.session.commit()
    print(f"[LOG] OTP verified for contact {contact}")
    return jsonify({"success": True, "message": "OTP verified"}), 200

# Verify OTP for forgot password
@app.route('/verify-forgot', methods=['POST'])
def verify_forgot():
    data = request.json
    contact = data.get('contact')
    otp_input = data.get('otp')

    if not contact or not otp_input:
        return jsonify({"success": False, "message": "Contact and OTP required"}), 400

    record = OTPCodes.query.filter_by(contact=contact, used=False).order_by(OTPCodes.created_at.desc()).first()
    if not record:
        return jsonify({"success": False, "message": "No OTP found"}), 400

    if datetime.utcnow() > record.expires_at:
        return jsonify({"success": False, "message": "OTP expired"}), 400

    if record.otp != otp_input:
        return jsonify({"success": False, "message": "Invalid OTP"}), 400

    record.used = True
    db.session.commit()

    return jsonify({"success": True, "message": "OTP verified. Proceed to reset password."}), 200


# Delete a single image from an incident
@app.route('/delete_incident_media/<int:incident_id>', methods=['DELETE'])
@jwt_required()
def delete_incident_media(incident_id):
    try:
        user_id = get_jwt_identity()
        print(f"[DELETE_MEDIA] User {user_id} requested deletion for incident {incident_id}")

        data = request.get_json()
        if not data or 'filename' not in data:
            print("[DELETE_MEDIA] No filename provided in request")
            return jsonify({"message": "filename is required"}), 400

        filename_to_remove = data['filename'].strip()
        print(f"[DELETE_MEDIA] Filename to remove: {filename_to_remove}")

        # Fetch the incident
        incident = Incidents.query.get(incident_id)
        if not incident:
            print(f"[DELETE_MEDIA] Incident {incident_id} not found")
            return jsonify({"message": "Incident not found"}), 404

        if not incident.media:
            print(f"[DELETE_MEDIA] Incident {incident_id} has no media")
            return jsonify({"message": "No media to delete"}), 400

        # Split media string and match by filename
        media_files = [m.strip() for m in incident.media.split(",") if m.strip()]
        print(f"[DELETE_MEDIA] Current media: {media_files}")

        # Remove matching filename(s)
        updated_media = [m for m in media_files if not m.endswith(filename_to_remove)]
        print(f"[DELETE_MEDIA] Updated media after removal: {updated_media}")

        # Update incident media
        incident.media = ",".join(updated_media) if updated_media else None
        db.session.commit()
        print(f"[DELETE_MEDIA] Incident {incident_id} media updated successfully")

        return jsonify({
            "message": "Media removed successfully",
            "incident_id": incident_id,
            "deleted_filename": filename_to_remove,
            "remaining_media": updated_media
        }), 200

    except Exception as e:
        print(f"[DELETE_MEDIA] Error: {e}")
        db.session.rollback()
        return jsonify({"message": f"Failed to remove media: {str(e)}"}), 500

@app.route('/reset-password', methods=['POST'])
def reset_password():
    data = request.json
    contact = data.get('contact')
    new_password = data.get('new_password')

    if not contact or not new_password:
        return jsonify({"success": False, "message": "Contact and new password required"}), 400

    user = Users.query.filter((Users.email==contact) | (Users.phone==contact)).first()
    if not user:
        return jsonify({"success": False, "message": "User not found"}), 404

    user.password_hash = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    db.session.commit()

    return jsonify({"success": True, "message": "Password updated successfully"})

@app.route("/update_contact", methods=["POST"])
@jwt_required()
def update_contact():
    data = request.get_json()
    new_email = data.get("email")
    new_phone = data.get("phone")
    otp_verified = data.get("otp_verified")

    user_id = get_jwt_identity()  # pulled from JWT token

    if not otp_verified:
        return jsonify({"error": "OTP not verified"}), 403

    # Find user in DB
    user = Users.query.get(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404

    # Check for unique email
    if new_email and Users.query.filter_by(email=new_email).first() and user.email != new_email:
        return jsonify({"error": "Email already exists"}), 400

    # Check for unique phone
    if new_phone and Users.query.filter_by(phone=new_phone).first() and user.phone != new_phone:
        return jsonify({"error": "Phone already exists"}), 400

    # Update contact info
    if new_email:
        user.email = new_email
    if new_phone:
        user.phone = new_phone

    db.session.commit()

    return jsonify({
        "message": "Contact updated",
        "user": {
            "id": user.id,
            "firstName": user.firstName,
            "lastName": user.lastName,
            "email": user.email,
            "phone": user.phone,
            "status": user.status,
            "role": user.role
        }
    }), 200

# GET route to retrieve all users
@app.route('/users_data', methods=['GET'])
@jwt_required()
def get_users():
    try:
        user_id = get_jwt_identity()
        current_user = Users.query.get(user_id)
        if not current_user:
            return jsonify({"error": "User not found"}), 404

        # Base query
        query = db.session.query(Users, Stations).outerjoin(Stations, Users.station_id == Stations.id)

        # Role-based filtering
        if current_user.role == "admin":
            # Admin sees all users except themselves and pending ones
            users = query.filter(
                Users.id != current_user.id,
                Users.role_status != "pending"
            ).all()

        elif current_user.role == "responder_head":
            # Head sees only users from the same station, excluding self and pending ones
            users = query.filter(
                Users.station_id == current_user.station_id,
                Users.id != current_user.id,
                Users.role_status != "pending"
            ).all()

        elif current_user.role in ["responder_personnel", "user"]:
            # Personnel and regular user only see themselves (skip pending check, since it's them)
            users = query.filter(Users.id == current_user.id).all()

        else:
            return jsonify({"error": "Unauthorized"}), 403

        users_list = []
        for user, station in users:
            users_list.append({
                "id": user.id,
                "firstName": user.firstName,
                "lastName": user.lastName,
                "email": user.email,
                "phone": user.phone,
                "role": user.role,
                "station_name": station.name if station else None,
                "station_id": station.station_id if station else None,
                "status": user.status,
                "role_status": user.role_status,
                "is_head": user.is_head,
                "is_trashed": user.is_trashed,
                "id_type": user.id_type,
                "id_number": user.id_number,
                "id_front_path": f"https://{BASE_IP}/{user.id_front_path}" if user.id_front_path else None,
                "id_back_path": f"https://{BASE_IP}/{user.id_back_path}" if user.id_back_path else None,
                "selfie_path": f"https://{BASE_IP}/{user.selfie_path}" if user.selfie_path else None,
                "created_at": user.created_at.strftime("%Y-%m-%d %H:%M:%S"),
                "updated_at": user.updated_at.strftime("%Y-%m-%d %H:%M:%S"),
            })

        return jsonify(users_list), 200

    except Exception as e:
        print(f"Error in /users_data: {e}")
        return jsonify({"error": str(e)}), 500

def parse_lat_lon(location_str):
    try:
        lat_str, lon_str = location_str.split(',')
        return float(lat_str.strip()), float(lon_str.strip())
    except:
        return None, None

def haversine(lat1, lon1, lat2, lon2):
    R = 6371  # km
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)
    a = sin(dlat/2)**2 + cos(radians(lat1))*cos(radians(lat2))*sin(dlon/2)**2
    c = 2 * asin(sqrt(a))
    return R * 1000 * c  # meters

@app.route('/save_fcm_token', methods=['POST'])
@jwt_required()
def savefcmtoken():
    try:
        user_id = get_jwt_identity()
        if not user_id:
            return jsonify({"error": "Unauthorized"}), 401

        data = request.get_json()
        fcm_token = data.get('fcm_token')
        if not fcm_token:
            return jsonify({"error": "FCM token is required"}), 400

        # Check if token already exists (avoid duplicates)
        existing_token = Fcm_tokens.query.filter_by(fcm_token=fcm_token).first()
        if existing_token:
            if existing_token.user_id != user_id:
                # If token was linked to another user (device switched accounts), update ownership
                existing_token.user_id = user_id
                db.session.commit()
                return jsonify({"message": "FCM token reassigned to this user"}), 200
            return jsonify({"message": "FCM token already exists"}), 200

        # Insert new token
        new_token = Fcm_tokens(user_id=user_id, fcm_token=fcm_token)
        db.session.add(new_token)
        db.session.commit()

        # Optional: limit to 5 devices per user
        tokens = (Fcm_tokens.query
                  .filter_by(user_id=user_id)
                  .order_by(Fcm_tokens.created_at.desc())
                  .all())
        if len(tokens) > 5:
            for old in tokens[5:]:
                db.session.delete(old)
            db.session.commit()

        return jsonify({"message": "FCM token saved successfully"}), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

@socketio.on('connect')
def handle_connect():
    # 1. Get the token from the query string (matches Android's "auth_token=$token")
    token = request.args.get('auth_token')

    if not token:
        print("⛔ [SOCKET] Connection Rejected: No token provided.")
        return False  # disconnects the client

    try:
        # 2. Verify the Token manually
        decoded = decode_token(token)
        
        # 'sub' is the standard field for user identity in JWT
        user_id = decoded['sub'] 
        
        # 3. Securely join the specific user room
        room_name = f"user_{user_id}"
        join_room(room_name)
        
        print(f"✅ [SOCKET] Secure Connection: User {user_id} joined room {room_name}")
        emit("connection_ack", {"status": "authenticated"}, to=room_name)

    except Exception as e:
        print(f"⛔ [SOCKET] Connection Rejected: Invalid Token. Error: {e}")
        return False  # disconnects the client

# We keep this listener because Android emits it, but we IGNORE the data
# to prevent users from spoofing IDs. The room is already joined in 'connect'.
@socketio.on('join_room')
def handle_join_room_event(data):
    pass



@app.route('/report_incident', methods=['POST'])
@jwt_required()
def report_incident():
    try:
        user_id = get_jwt_identity()
        user = Users.query.get(int(user_id))
        if not user:
            return jsonify({"error": "User not found"}), 404

        data = request.form
        station_ids_raw = data.get('station_ids')
        if not station_ids_raw:
            return jsonify({"error": "Station IDs missing"}), 400
        station_ids = [int(s.strip()) for s in station_ids_raw.split(',') if s.strip().isdigit()]

        # Media upload
        media_paths = []
        if 'media' in request.files:
            upload_dir = app.config['UPLOAD_FOLDER']
            os.makedirs(upload_dir, exist_ok=True)
            for file in request.files.getlist('media'):
                filename = secure_filename(file.filename)
                path = os.path.join(upload_dir, filename)
                file.save(path)
                media_paths.append(f"/uploads/{filename}")

        # Incident details
        incident_type = data.get('incidentType')
        sub_type = data.get('subType')
        incident_description = data.get('incidentDescription')
        incident_time = data.get('incidentTime') or datetime.utcnow().strftime("%H:%M:%S")
        location_str = data.get('location', '0,0')
        readable_location = data.get('processed_location', 'Unknown Location')

        try:
            lat_new, lon_new = map(float, location_str.split(','))
        except:
            lat_new, lon_new = 0.0, 0.0

        # Patient info
        if incident_type == "Medical Emergency":
            is_conscious = data.get('isConscious', 'false').lower() == 'true'
            patient_name = data.get('patientName')
            patient_age = data.get('patientAge')
            patient_gender = data.get('patientGender')
        else:
            is_conscious = patient_name = patient_age = patient_gender = None

        # Prevent duplicate report from same user
        recent_reports = (
            db.session.query(Reports, Incidents)
            .join(Incidents, Reports.incident_id == Incidents.id)
            .filter(
                Reports.user_id == user.id,
                Incidents.status != 'done',
                Reports.is_deleted == False,
            )
            .all()
        )

        if incident_type != "Others":  # Skip duplicate validation for 'Other'
            for report, inc in recent_reports:
                try:
                    lat_old, lon_old = map(float, inc.location.split(','))
                    dist = haversine(lat_old, lon_old, lat_new, lon_new)
                    if dist <= 200 and inc.incidentType == incident_type and inc.subType == sub_type:
                        return jsonify({
                            "error": "Duplicate report detected for the same incident area."
                        }), 409
                except:
                    continue
        
        # Find similar incident (within 200m)
        nearest_incident = None
        nearest_distance = float("inf")
        
        # Skip nearest incident linking for 'Other'
        active_incidents = []
        if incident_type != "Others":
            active_incidents = Incidents.query.filter(
                Incidents.incidentType == incident_type,
                Incidents.subType == sub_type,
                Incidents.status != "done"
            ).all()

        for inc in active_incidents:
            lat_old, lon_old = parse_lat_lon(inc.location)
            if lat_old is None or lon_old is None:
                continue
            dist = haversine(lat_old, lon_old, lat_new, lon_new)
            if dist <= 200 and dist < nearest_distance:
                nearest_incident = inc
                nearest_distance = dist

        send_alert = False

        if nearest_incident:
            if nearest_incident.status == "cancelled":
                nearest_incident.status = "alert"
                nearest_incident.incidentTime = incident_time
                nearest_incident.incidentDescription = incident_description
                nearest_incident.contactInfo = user.phone
                send_alert = True
            if media_paths:
                old_media = nearest_incident.media.split(",") if nearest_incident.media else []
                merged_media = list(dict.fromkeys(old_media + media_paths))
                nearest_incident.media = ",".join(merged_media)
            db.session.commit()
            main_incident_id = nearest_incident.id
        else:
            # Create new incident
            new_incident = Incidents(
                incidentType=incident_type,
                subType=sub_type,
                processed_location=readable_location,
                location=location_str,
                incidentDescription=incident_description,
                incidentTime=incident_time,
                contactInfo=user.phone,
                media=",".join(media_paths),
                user_id=user.id,
                isConscious=is_conscious,
                patientName=patient_name,
                patientAge=patient_age,
                patientGender=patient_gender,
                status="alert"
            )
            db.session.add(new_incident)
            db.session.commit()
            main_incident_id = new_incident.id
            send_alert = True

        # Link stations
        for sid in station_ids:
            if not IncidentStations.query.filter_by(incident_id=main_incident_id, station_id=sid).first():
                db.session.add(IncidentStations(incident_id=main_incident_id, station_id=sid))
        db.session.commit()

        # Save report
        new_report = Reports(
            incident_id=main_incident_id,
            user_id=user.id,
            contactInfo=user.phone,
            processed_location=readable_location,
            location=location_str,
            incidentTime=incident_time,
            description=incident_description,
            subType=sub_type,
            isConscious=is_conscious,
            patientName=patient_name,
            patientAge=patient_age,
            patientGender=patient_gender,
            media=",".join(media_paths)
        )
        db.session.add(new_report)
        db.session.commit()

        # Broadcast alert only if new or reactivated
        if send_alert:
            try:
                users_to_alert = Users.query.filter(
                    Users.station_id.in_(station_ids),
                    (
                        (Users.role == 'responder_head') |
                        (Users.role == 'responder_personnel')
                    )
                ).all()

                for u in users_to_alert:
                    target_room = f"user_{u.id}"
    
                    # FIX: Use u.station_id and readable_location
                    payload = {
                        "incident_id": str(main_incident_id),
                        "type": "emergency",
                        "location": readable_location,  # ✅ Fixed variable name
                        "station_id": str(u.station_id), # ✅ Fixed variable name
                        "status": "active"
                    }
                
                    # FIX: Added namespace='/' to ensure Android receives it
                    socketio.emit("incident_alert", payload, room=target_room, namespace='/')
                    
                    print(f"📢 [SOCKET] Alert sent to room: {target_room}")
                    
                    tokens = [t.fcm_token for t in Fcm_tokens.query.filter_by(user_id=u.id).all()]
                    for token in tokens:
                        try:
                            message = messaging.Message(
                                # 1. DATA: This triggers the Kotlin 'if (type == "emergency")' siren and JS navigation
                                data={
                                    "title": "🚨 NEW INCIDENT ALERT",
                                    "body": f"{sub_type} reported at {readable_location}",
                                    "incident_id": str(main_incident_id),
                                    "full_screen": "true",
                                    "type": "emergency" # Crucial for your Kotlin check
                                },
                                
                                # 2. ANDROID CONFIG: This handles the hardware priority and the siren channel
                                android=messaging.AndroidConfig(
                                    priority="high", # Wakes up the phone from deep sleep
                                    ttl=25,           # Delivers immediately
                                ),
                                token=token
                            )
                            print(f"[DEBUG] FCM sent successfully to token {token}")
                            response = messaging.send(message)
                            print(f"[FCM SENT] User {u.id}, Token {token}, Response: {response}")

                        except messaging.UnregisteredError:
                            Fcm_tokens.query.filter_by(fcm_token=token).delete()
                            db.session.commit()
                        except Exception as fcm_error:
                            print(f"[ERROR] FCM failed for user {u.id}: {fcm_error}")
                    
            except Exception as e:
                print(f"[ERROR] Socket or FCM broadcast failed: {e}")

        return jsonify({
            "message": "Report submitted successfully",
            "incident_id": main_incident_id,
            "report_id": new_report.id
        }), 201

    except Exception as e:
        db.session.rollback()
        print(f"[ERROR] Report incident failed: {e}")
        return jsonify({"error": str(e)}), 500

#@app.route('/test_socket/<int:user_id>')
#def test_socket(user_id):
#    room = f"user_{user_id}"
#    test_payload = {
#        "incident_id": f"TEST_{time.time()}", # Unique ID every time!
#        "type": "test_alert",
#        "location": "Testing Socket Connection",
#        "station_id": "1",
#       "status": "active"
#    }
    
 #   # We emit to the specific room AND the default namespace
  #  socketio.emit("incident_alert", test_payload, to=room, namespace='/')
    
   # return f"Test alert sent to {room}"

@app.route('/check_duplicate_incident', methods=['POST'])
@jwt_required()
def check_duplicate_incident():
    try:
        data = request.get_json()
        incident_type = data.get('incidentType')
        sub_type = data.get('subType')
        location = data.get('location')

        if not incident_type or not sub_type or not location:
            return jsonify({"error": "Missing required fields"}), 400

        try:
            lat, lon = map(float, location.split(','))
        except Exception:
            return jsonify({"error": "Invalid location format"}), 400

        range_limit = 0.5  # kilometers
        nearby_incidents = Incidents.query.filter(
            Incidents.incidentType == incident_type,
            Incidents.subType == sub_type,
            Incidents.status != "done"
        ).all()

        for incident in nearby_incidents:
            if not incident.location:
                continue
            try:
                inc_lat, inc_lon = map(float, incident.location.split(','))
            except Exception:
                continue

            distance = haversine(lat, lon, inc_lat, inc_lon) / 1000
            if distance <= range_limit:
                return jsonify({
                    "duplicate": True,
                    "existingIncident": incident.id,
                    "existingLocation": incident.processed_location
                }), 200

        return jsonify({"duplicate": False}), 200

    except Exception as e:
        print(f"[ERROR /check_duplicate_incident]: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/responder_dashboard', methods=['GET'])
@jwt_required()
def responder_dashboard():
    try:
        user_id = get_jwt_identity()
        if not user_id:
            return jsonify({"error": "Unauthorized"}), 401

        user = Users.query.get(user_id)
        if not user:
            return jsonify({"error": "User not found"}), 404

        # Concatenate firstName and lastName
        full_name = func.concat_ws(' ', Users.firstName, Users.lastName)

        query = db.session.query(
            Incidents.id,
            func.count(Reports.id).label('report_count'),
            func.string_agg(full_name, ',').label('reporter_names')
        ).outerjoin(Reports, Reports.incident_id == Incidents.id
        ).outerjoin(Users, Users.id == Reports.user_id)

        # Filter for responder role
        if user.role == "responder_personnel":
            query = query.join(
                IncidentStations,
                IncidentStations.incident_id == Incidents.id
            ).filter(
                IncidentStations.station_id == user.station_id
            )

        incidents_with_counts = query.group_by(Incidents.id).all()

        dashboard_data = [
            {
                "incident_id": inc.id,
                "report_count": inc.report_count,
                "reporter_names": inc.reporter_names.split(',') if inc.reporter_names else []
            }
            for inc in incidents_with_counts
        ]

        return jsonify(dashboard_data), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

# GET route to retrieve all incidents
@app.route('/incident_data', methods=['GET'])
@jwt_required()
def get_data():
    try:
        user_id = get_jwt_identity()
        if not user_id:
            return jsonify({"error": "Unauthorized"}), 401

        user = Users.query.get(user_id)
        if not user:
            return jsonify({"error": "User not found"}), 404

        # Role-based incident fetching
        if user.role in ["responder_head", "responder_personnel"]:
            incidents = (
                db.session.query(Incidents)
                .join(IncidentStations, IncidentStations.incident_id == Incidents.id)
                .filter(
                    IncidentStations.station_id == user.station_id,
                    Incidents.is_trashed == False
                )
                .all()
            )
        else:
            incidents = Incidents.query.filter_by(is_trashed=False).all()

        data_list = []

        for inc in incidents:
            try:
                # Get all responder records for this incident
                responders = IncidentResponders.query.filter_by(incident_id=inc.id).all()

                # Collect responder statuses per responder_id
                responder_status_list = []
                for resp in responders:
                    if resp.responder:
                        responder_status_list.append({
                            "station_id": resp.responder.station_id,
                            "responder_id": resp.responder.id,
                            "responder_name": f"{resp.responder.firstName} {resp.responder.lastName}",
                            "status": resp.status
                        })

                # Check if the current user is one of the responders
                user_responder = next(
                    (r for r in responders if str(r.responder_id) == str(user_id)),
                    None
                )
                
                if user_responder:
                    # User has a personal responder record
                    incident_status = inc.status
                    responder_status = user_responder.status
                
                    if incident_status == "ongoing" and responder_status == "alert":
                        responder_status_display = "pending"
                    elif incident_status == "done" and responder_status in ["alert", "ongoing"]:
                        responder_status_display = "done"
                    elif incident_status == "ongoing" and responder_status == "done":
                        responder_status_display = "done"
                    else:
                        responder_status_display = responder_status
                
                    print(f"[DEBUG] Match found: user_id={user_id}, responder_id={user_responder.responder_id}, incident={incident_status}, responder={responder_status} -> display={responder_status_display}")
                
                else:
                    # User has no personal responder record, compute station-level status
                    user_station_id = user.station_id  # assume Users table has station_id
                    station_record = next(
                        (s for s in inc.stations if s.station_id == user_station_id),
                        None
                    )
                
                    if station_record:
                        # Get all responders assigned to this station for this incident
                        station_responders = [
                            r for r in responders
                            if r.incident_id == inc.id and r.responder.station_id == user_station_id
                        ]
                
                        if station_responders:
                            # Count statuses
                            status_counts = {"done": 0, "ongoing": 0, "pending": 0, "alert": 0}
                            for r in station_responders:
                                if r.status in status_counts:
                                    status_counts[r.status] += 1
                
                            # Determine the "most advanced" status based on number of responders
                            # Priority: done > ongoing > incoming > pending
                            if status_counts["done"] >= max(status_counts["ongoing"], status_counts["pending"], status_counts["alert"]):
                                responder_status_display = "done"
                            elif status_counts["ongoing"] >= max(status_counts["done"], status_counts["pending"], status_counts["alert"]):
                                responder_status_display = "ongoing"
                            elif status_counts["alert"] >= max(status_counts["done"], status_counts["ongoing"], status_counts["alert"]):
                                responder_status_display = "alert"
                            else:
                                responder_status_display = "alert"
                
                        else:
                            # No responders assigned yet, fallback to station status
                            responder_status_display = "alert"
                
                        print(f"[DEBUG] No personal responder record. Station {user_station_id} computed status='{responder_status_display}'")
                    else:
                        responder_status_display = "unassigned"
                        print(f"[DEBUG] No station record found for user_id={user_id}, defaulting to 'unassigned'")
                
                # Collect station data
                station_ids = [s.station.id for s in inc.stations if s.station]
                reporter_name = f"{inc.user.firstName} {inc.user.lastName}" if inc.user else "Unknown User"

                stations_list = []
                incidents_station_status = {}

                for inc_station in inc.stations:
                    if not inc_station.station:
                        continue

                    station_info = {
                        "station_id": inc_station.station.id,
                        "station_id_str": inc_station.station.station_id,
                        "station_name": inc_station.station.name,
                        "contact": inc_station.station.contact or "No contact",
                        "status": getattr(inc_station, "status", "unassigned")
                    }

                    stations_list.append(station_info)
                    incidents_station_status[inc_station.station.id] = getattr(inc_station, "status", "unassigned")

                # Collect media list
                reports = Reports.query.filter_by(
                    incident_id=inc.id, is_deleted=False
                ).all()

                merged_media = []
                seen = set()
                for r in reports:
                    if not r.media:
                        continue
                    for m in r.media.split(","):
                        m = m.strip()
                        if not m:
                            continue
                        if m in seen:
                            continue
                        seen.add(m)
                        merged_media.append(f"https://{BASE_IP}{m}")
                

                # Append formatted incident data
                data_list.append({
                    "id": inc.id,
                    "incidentType": inc.incidentType,
                    "user_id": inc.user_id,
                    "subType": inc.subType,
                    "location": inc.location,
                    "readable_location": inc.processed_location,
                    "incidentDescription": inc.incidentDescription,
                    "incidentTime": inc.incidentTime,
                    "contactInfo": inc.contactInfo,
                    "media": merged_media,
                    "created_at": inc.created_at.strftime("%Y-%m-%d %H:%M:%S"),
                    "status": inc.status,
                    "station_status": inc.status,
                    "responder_status": responder_status_display,
                    "responder_details": responder_status_list,
                    "incidents_station_status": incidents_station_status,
                    "reporter_name": reporter_name,
                    "stations": stations_list,
                    "station_ids": station_ids
                })

            except Exception as inner_err:
                print(f"Error processing incident {inc.id}: {inner_err}")

        return jsonify(data_list), 200

    except Exception as e:
        print(f"Server error in /incident_data: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/incident/<int:incident_id>/stations', methods=['GET'])
@jwt_required()
def get_incident_stations(incident_id):
    try:
        incident_links = (
            db.session.query(IncidentStations, Stations)
            .join(Stations, Stations.id == IncidentStations.station_id)
            .filter(IncidentStations.incident_id == incident_id)
            .all()
        )

        result = []
        for link, station in incident_links:
            result.append({
                "id": link.id,
                "station_id": station.id,              
                "station_name": station.name,
                "address": station.address,
                "acceptDecline": link.acceptDecline,   # accepted / declined
                "status": link.status,                 # active / done / cancelled
                "remarks": link.remarks
            })

        return jsonify(result), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/incident/<int:incident_id>/station/<int:station_id>/status', methods=['PUT'])
@jwt_required()
def update_station_status(incident_id, station_id):
    current_user_id = get_jwt_identity()
    data = request.get_json()
    acceptDecline = data.get("acceptDecline")
    remarks = data.get("remarks", None)

    # Find the station link
    link = IncidentStations.query.filter_by(
        incident_id=incident_id, station_id=station_id
    ).first()
    if not link:
        return jsonify({"error": "Station not linked to this incident"}), 404

    # Fetch station name
    station_name = link.station.name if hasattr(link.station, 'name') else "Station"

    # Update status and remarks
    link.acceptDecline = acceptDecline
    link.remarks = remarks
    link.status = "assigned" if acceptDecline == "accepted" else "declined"

    responder_status = "alert" if acceptDecline == "accepted" else "declined"
    assignment_status = "assigned" if acceptDecline == "accepted" else "declined"

    # Update or create IncidentResponders entry
    responder_entry = IncidentResponders.query.filter_by(
        incident_id=incident_id,
        responder_id=current_user_id
    ).first()
    if not responder_entry:
        responder_entry = IncidentResponders(
            incident_id=incident_id,
            responder_id=current_user_id,
            status=responder_status
        )
        db.session.add(responder_entry)
    else:
        responder_entry.status = responder_status

    # Update or create ResponderAssignments entry
    assignment_entry = ResponderAssignments.query.filter_by(
        incident_id=incident_id,
        responder_id=current_user_id
    ).first()
    if not assignment_entry:
        assignment_entry = ResponderAssignments(
            incident_id=incident_id,
            responder_id=current_user_id,
            assignment_status=assignment_status,
            responder_status=responder_status
        )
        db.session.add(assignment_entry)
    else:
        assignment_entry.assignment_status = assignment_status
        assignment_entry.responder_status = responder_status

    db.session.commit()

    # Send FCM notifications to all reporters if accepted
    if acceptDecline == "accepted":
        reports = Reports.query.filter_by(incident_id=incident_id).all()
        user_ids = [r.user_id for r in reports]

        tokens = Fcm_tokens.query.filter(Fcm_tokens.user_id.in_(user_ids)).all()
        fcm_tokens = [t.fcm_token for t in tokens]

        if fcm_tokens:
            print(f"Sending FCM to tokens: {fcm_tokens}")  # log all tokens
            for report in reports:
                # Include report subtype in the message
                message_body = f"Your report has been accepted by {station_name}."
                
                # Fetch tokens for this specific user
                user_tokens = [t.fcm_token for t in tokens if t.user_id == report.user_id]
                for token in user_tokens:
                    message = messaging.Message(
                        data={
                            "type": "update",  # 🔥 Changed from emergency to update
                            "incident_id": str(incident_id),
                            "title": "Report Accepted",
                            "body": message_body,
                        },
                        android=messaging.AndroidConfig(
                            priority="high", # "normal" is the default for non-critical messages
                            ttl=25 #is usually for immediate high-priority; 
                            # for default, you can let FCM handle the timing.
                        ),
                        token=token
                    )
                    try:
                        resp = messaging.send(message)
                        print(f"FCM sent successfully: {resp}")
                    except Exception as e:
                        print(f"FCM failed: {e}")
                
    return jsonify({"message": "Status updated successfully"}), 200

# adding remarks and notification for all users 
@app.route('/incidents/<int:incident_id>/remarks', methods=['POST'])
@jwt_required()
def add_incident_remark(incident_id):
    try:
        user_id = get_jwt_identity()
        user = Users.query.get(user_id)

        if not user or user.role != 'admin':
            return jsonify({"error": "Only admins can add remarks"}), 403

        data = request.get_json()
        remark = data.get("remark", "").strip()
        media = data.get("media", "")
        print("Media files" , media)

        if not remark:
            return jsonify({"error": "Remark cannot be empty"}), 400

        incident = Incidents.query.get(incident_id)
        if not incident:
            return jsonify({"error": "Incident not found"}), 404

        # Update incident
        incident.adminRemarks = remark
        incident.validated = True

        # Update media field if provided
        if isinstance(media, str):
            media = media.strip()
            incident.media = media  # empty string clears the value
        else:
            incident.media = ""

        db.session.commit()

        print(f"Incident {incident.id} validated with remark: {remark} and media: {incident.media}")

        # --- Send FCM to all tokens ---
        tokens = [t.fcm_token for t in Fcm_tokens.query.all() if t.fcm_token]
        if tokens:
            batch_size = 500
            for i in range(0, len(tokens), batch_size):
                chunk = tokens[i:i+batch_size]

                # Prepare the remark string safely
                safe_remark = str(remark) if remark else ""
                safe_body = f"Description: {safe_remark}" if safe_remark else "New update received"

                # Define Android Config (Optional, but good for control)
                android_config = messaging.AndroidConfig(
                    priority="high",  # "normal" saves battery. Use "high" ONLY for alarms.
                    ttl=3600            # Keep message alive for 1 hour if phone is offline
                )

                message = messaging.MulticastMessage(
                    data={
                        "title": "New Incident Update❗",
                        "body": safe_body,
                        "incident_id": str(incident.id),  # Must be string
                        "remark": safe_remark,            # Must be string
                        "type": "general_update"
                    },
                    android=android_config, # Use the config defined above
                    tokens=chunk
                )

                try:
                    response = messaging.send_each_for_multicast(message)
                    success_count = sum(1 for r in response.responses if r.success)
                    failure_count = sum(1 for r in response.responses if not r.success)
                    print(f"Sent to {len(chunk)} tokens. Success: {success_count}, Failures: {failure_count}")
                except Exception as e:
                    print(f"Error sending batch: {e}")
                    
        return jsonify({
            "message": "Remark added, incident validated, media updated, and users notified",
            "incident_id": incident.id,
            "adminRemarks": incident.adminRemarks,
            "media": incident.media,
            "validated": incident.validated
        }), 200

    except Exception as e:
        db.session.rollback()
        print("Error:", e)
        return jsonify({"error": "Failed to update incident"}), 500

#check unvalidated reports 
@app.route('/incidents/done/unvalidated', methods=['GET'])
@jwt_required()
def get_done_unvalidated_incidents():
    try:
        user_id = get_jwt_identity()
        user = Users.query.get(user_id)

        if not user:
            return jsonify({"error": "User not found"}), 404

        results = (
            db.session.query(Incidents, Reports)
            .outerjoin(Reports, Reports.incident_id == Incidents.id)
            .filter(
                Incidents.status == "done",
                (Incidents.validated == False),
                Incidents.is_trashed == False
            )
            .all()
        )

        incident_dict = {}

        for inc, report in results:
            if inc.id not in incident_dict:
                incident_dict[inc.id] = {
                    "id": inc.id,
                    "incidentType": inc.incidentType,
                    "location": inc.location,
                    "incidentDescription": inc.incidentDescription,
                    "incidentTime": inc.incidentTime,
                    "contactInfo": inc.contactInfo,
                    "media": [],
                    "created_at": inc.created_at.strftime("%Y-%m-%d %H:%M:%S"),
                    "status": inc.status,
                    "adminRemarks": inc.adminRemarks,
                    "validated": inc.validated,
                }

            # Collect media from Reports table (if any)
            if report and report.media:
                if isinstance(report.media, str):
                    incident_dict[inc.id]["media"].extend(
                        [m.strip() for m in report.media.split(",")]
                    )
                elif isinstance(report.media, list):
                    incident_dict[inc.id]["media"].extend(report.media)

        # Deduplicate media lists
        for inc_id in incident_dict:
            incident_dict[inc_id]["media"] = list(
                dict.fromkeys(incident_dict[inc_id]["media"])
            )

        return jsonify(list(incident_dict.values())), 200

    except Exception as e:
        print("Error:", e)
        return jsonify({"error": "Failed to fetch incidents"}), 500

#check all data of validated reprts 
@app.route('/incidents/done/validated', methods=['GET'])
@jwt_required()
def get_done_validated_incidents():
    try:
        results = Incidents.query.filter(
            Incidents.status == "done",
            Incidents.validated == True,
            Incidents.is_trashed == False
        ).all()

        incident_list = []

        for inc in results:
            media_array = []
            if inc.media:
                # Split by comma, trim spaces
                media_array = [m.strip() for m in inc.media.split(",") if m.strip()]
            
            incident_list.append({
                "id": inc.id,
                "incidentType": inc.incidentType,
                "subType": inc.subType,
                "location": inc.location,
                "incidentDescription": inc.incidentDescription,
                "incidentTime": inc.incidentTime,
                "contactInfo": inc.contactInfo,
                "processLocation": inc.processed_location,
                "media": media_array,
                "created_at": inc.created_at.strftime("%Y-%m-%d %H:%M:%S"),
                "status": inc.status,
                "validated": inc.validated,
                "adminRemarks": inc.adminRemarks,
            })

        print(f"[GET_DONE_VALIDATED] Returning {len(incident_list)} incidents")
        return jsonify(incident_list), 200

    except Exception as e:
        print(f"[GET_DONE_VALIDATED] Error: {e}")
        return jsonify({"error": "Failed to fetch incidents"}), 500

#admin put a remarks 
@app.route("/incidents/<int:incident_id>", methods=["PUT"])
@jwt_required()
def update_incident(incident_id):
    user_id = get_jwt_identity()
    user = Users.query.get(user_id)

    if not user or user.role != "admin":
        return jsonify({"error": "Unauthorized"}), 403

    data = request.get_json()
    admin_remarks = data.get("adminRemarks")
    if not admin_remarks:
        return jsonify({"error": "adminRemarks is required"}), 400

    incident = Incidents.query.get(incident_id)
    if not incident:
        return jsonify({"error": "Incident not found"}), 404

    incident.adminRemarks = admin_remarks
    incident.validated = True  # auto-validate on admin remark
    db.session.commit()

    return jsonify({"message": "Incident updated", "incident": {
        "id": incident.id,
        "adminRemarks": incident.adminRemarks,
        "validated": incident.validated
    }})

#delete admin remarks to none and set the validated to false 
@app.route("/incidents/<int:incident_id>", methods=["DELETE"])
@jwt_required()
def delete_incident(incident_id):
    user_id = get_jwt_identity()
    user = Users.query.get(user_id)

    if not user or user.role != "admin":
        return jsonify({"error": "Unauthorized"}), 403

    incident = Incidents.query.get(incident_id)
    if not incident:
        return jsonify({"error": "Incident not found"}), 404

    # "Soft delete" by clearing admin remarks and marking unvalidated
    incident.adminRemarks = None
    incident.validated = False # or None depending on your DB setup
    db.session.commit()

    return jsonify({"message": "Incident reset successfully", "incident": {
        "id": incident.id,
        "adminRemarks": incident.adminRemarks,
        "validated": incident.validated
    }})

@app.route('/updateResponders_location', methods=['POST'])
def updateResponders_location():
    data = request.get_json()
    user_id = data.get('user_id')
    latitude = data.get('latitude')
    longitude = data.get('longitude')

    # Ensure user_id is int and lat/lon are float
    try:
        user_id = int(user_id)
        latitude = float(latitude)
        longitude = float(longitude)
    except (TypeError, ValueError):
        return jsonify({'error': 'Invalid user_id, latitude, or longitude type'}), 400

    if not user_id or latitude is None or longitude is None:
        return jsonify({'error': 'Missing user_id, latitude, or longitude'}), 400

    # Find existing location for user or create new
    location = ResponderLocation.query.filter_by(user_id=user_id).first()

    if location:
        location.latitude = latitude
        location.longitude = longitude
        location.updated_at = datetime.now(timezone.utc)   # Always update timestamp
    else:
        location = ResponderLocation(
            user_id=user_id,
            latitude=latitude,
            longitude=longitude,
            updated_at=datetime.utcnow()
        )
        db.session.add(location)

    # Add debug print
    print(f"Received location update: user_id={user_id}, latitude={latitude}, longitude={longitude}")

    try:
        db.session.commit()
        return jsonify({'message': 'Location updated successfully'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Database error: {str(e)}'}), 500

@app.route('/login', methods=['POST'])
def login():
    try:
        data = request.json
        contact = data.get('contact')
        password = data.get('password')

        if not contact or not password:
            return jsonify({"message": "Missing required fields"}), 400

        # Check if contact is email or phone
        if '@' in contact:
            user = Users.query.filter_by(email=contact).first()
        else:
            user = Users.query.filter_by(phone=contact).first()

        if user and bcrypt.checkpw(password.encode('utf-8'), user.password_hash.encode('utf-8')):
            # Create access token (short-lived)
            access_token = create_access_token(identity=str(user.id), expires_delta=timedelta(hours=24))
            user.token = access_token

            # Create refresh token (long-lived) and store in database
            refresh_token_str = str(uuid.uuid4())
            expires_at = datetime.now(timezone.utc) + timedelta(days=30)

            # Optional: create RefreshToken table with user_id, token, expires_at
            db.session.add(RefreshToken(user_id=user.id, token=refresh_token_str, expires_at=expires_at))
            print("Stored hash:", user.password_hash)
            print("Password bytes:", password.encode('utf-8'))

            db.session.commit()

            return jsonify({
                "message": "Login successful",
                "id": user.id,
                "name": f"{user.firstName} {user.lastName}",
                "token": access_token,
                "refresh_token": refresh_token_str,
                "role": user.role,
                "status": user.status,
                "station_id": user.station_id,
                "is_head": user.is_head,
                
            }), 200
        else:
            return jsonify({"message": "Invalid email or password"}), 401

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/add_user', methods=['POST'])
def add_user():
    try:
        data = request.form
        firstName = data.get('firstName')
        lastName = data.get('lastName')
        email = data.get('email')
        phone = data.get('phoneNumber')
        password = data.get('password')
        age = data.get('age')  # Add age field
        idType = data.get('idType')
        idNumber = data.get('idNumber')

        # Check for missing fields
        if not all([firstName, lastName, email, phone, password, age, idType, idNumber]):
            return jsonify({"error": "Missing required fields"}), 400

        # Validate age
        if not age.isdigit() or int(age) <= 0:
            return jsonify({"error": "Age must be a valid positive number"}), 400

        # Check if email or phone number already exists
        if Users.query.filter_by(email=email).first():
            return jsonify({"error": "Email is already registered"}), 400
        if Users.query.filter_by(phone=phone).first():
            return jsonify({"error": "Phone number is already registered"}), 400

        # Hash the password
        password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        print("Stored hash:", password_hash)
        print("Password bytes:", password.encode('utf-8'))

        # Handle file uploads
        front_id_path, back_id_path, selfie_path = None, None, None
        if 'frontIdImage' in request.files:
            front_id_file = request.files['frontIdImage']
            front_id_filename = secure_filename(front_id_file.filename)
            front_id_full_path = os.path.join(app.config['FRONT_ID_FOLDER'], front_id_filename)
            front_id_file.save(front_id_full_path)
            front_id_path = f"validate_id/front_id/{front_id_filename}"  # Save relative path

        if 'backIdImage' in request.files:
            back_id_file = request.files['backIdImage']
            back_id_filename = secure_filename(back_id_file.filename)
            back_id_full_path = os.path.join(app.config['BACK_ID_FOLDER'], back_id_filename)
            back_id_file.save(back_id_full_path)
            back_id_path = f"validate_id/back_id/{back_id_filename}"  # Save relative path

        if 'selfieImage' in request.files:
            selfie_file = request.files['selfieImage']
            selfie_filename = secure_filename(selfie_file.filename)
            selfie_full_path = os.path.join(app.config['SELFIE_ID_FOLDER'], selfie_filename)
            selfie_file.save(selfie_full_path)
            selfie_path = f"validate_id/selfie_with_id/{selfie_filename}"  # Save relative path

        # Create new user
        new_user = Users(
            lastName=lastName,
            firstName=firstName,
            email=email,
            phone=phone,
            password_hash=password_hash,
            age=int(age),  # Save age as an integer
            id_type=idType,
            id_number=idNumber,
            id_front_path=front_id_path,
            id_back_path=back_id_path,
            selfie_path=selfie_path
        )
        db.session.add(new_user)
        db.session.commit()

        return jsonify({"message": "User added successfully"}), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

@app.route('/auth/refresh', methods=['POST'])
def refresh():
    data = request.json
    refresh_token = data.get('refresh_token') 

    if not refresh_token:
        return jsonify({"error": "Refresh token required"}), 400

    token_entry = RefreshToken.query.filter_by(token=refresh_token).first()
    if not token_entry:
        return jsonify({"error": "Invalid refresh token"}), 401

    # generate new access token
    new_token = create_access_token(identity=str(token_entry.user_id), expires_delta=timedelta(hours=24))
    return jsonify({"token": new_token})

@app.route('/auth/logout', methods=['POST'])
def logout():
    data = request.get_json()
    refresh_token_str = data.get('refresh_token')  
    print("Logout request received with refresh token:", refresh_token_str)
    if refresh_token_str:
        # delete from database
        RefreshToken.query.filter_by(token=refresh_token_str).delete()
        db.session.commit()
        return jsonify(message='Logged out successfully')
    else:
        return jsonify(message='No refresh token provided'), 400

@app.route('/auth/verify-role', methods=['GET'])
@jwt_required()
def verify_role():
    user_id = get_jwt_identity()  # get user ID from token
    user = Users.query.filter_by(id=user_id).first()
    
    if not user:
        return jsonify({"message": "User not found"}), 404
    
    return jsonify({"role": user.role})

@app.route('/users_profile', methods=['GET'])
@jwt_required()
def get_user_profile():
    try:
        user_id = get_jwt_identity()
        if not user_id:
            return jsonify({"error": "Invalid token"}), 401

        user = Users.query.get(int(user_id))
        if not user:
            return jsonify({"error": "User not found"}), 404

        # 1. Fetch the Station Name using the user's station_id
        station_name = None
        if user.station_id:
            station = Stations.query.filter_by(id=user.station_id).first()
            if station:
                station_name = station.name

        pendingstatus = RoleRequests.query.filter_by(user_id=int(user_id)).all()

        user_data = {
            "id": user.id,
            "firstName": user.firstName,
            "lastName": user.lastName,
            "email": user.email,
            "phone": user.phone,
            "age": user.age,
            "avatar": user.avatar,
            "role": user.role,
            "role_status": user.role_status,
            "station_id": user.station_id,
            "station_name": station_name,  # ✅ Added this line
            "is_head": user.is_head,
            "role_status1": [{'status': rr.status} for rr in pendingstatus]
        }

        return jsonify(user_data), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

@app.route('/update_profile', methods=['POST'])
@jwt_required()  # Require JWT token
def update_profile():
    try:
        data = request.form
        user_id = get_jwt_identity()
        user = Users.query.get(int(user_id))  # Convert user_id to integer

        if not user:
            return jsonify({"message": "User not found"}), 404

        firstName = data.get('firstName')
        lastName = data.get('lastName')
        email = data.get('email')
        phone = data.get('phone')
        age = data.get('age')
        role = data.get('role')  # Include role in update
        currentPassword = data.get('currentPassword')
        confirmPassword = data.get('confirmPassword')

        if not firstName or not lastName or not email or not phone:
            return jsonify({"message": "Missing required fields"}), 400

        if age and (not age.isdigit() or int(age) <= 0):
            return jsonify({"message": "Age must be a valid positive number"}), 400

        if currentPassword and confirmPassword:
            # Validate current password
            if not bcrypt.checkpw(currentPassword.encode('utf-8'), user.password_hash.encode('utf-8')):
                return jsonify({"message": "Current password is incorrect"}), 400
            # Hash and update the new password
            user.password_hash = bcrypt.hashpw(confirmPassword.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

        if 'avatar' in request.files:
            # Remove old avatar file if it exists
            if user.avatar:
                old_avatar_path = os.path.join(app.config['Avatar_Folder'], user.avatar)
                if os.path.exists(old_avatar_path):
                    os.remove(old_avatar_path)

            # Save new avatar file
            avatar_file = request.files['avatar']
            timestamp = datetime.now().strftime("%Y%m%d%H%M%S")  # Generate timestamp
            avatar_filename = f"{timestamp}_{secure_filename(avatar_file.filename)}"
            avatar_path = os.path.join(app.config['Avatar_Folder'], avatar_filename)
            avatar_file.save(avatar_path)
            user.avatar = avatar_filename

        # Update other user details
        user.firstName = firstName
        user.lastName = lastName
        user.email = email
        user.phone = phone
        user.age = int(age) if age else user.age  # Update age if provided
        user.role = role if role else user.role  # Update role if provided
        db.session.commit()  # Commit all changes, including password update

        return jsonify({"message": "Profile updated successfully"}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500
        
@app.route('/update_password', methods=['POST'])
@jwt_required()
def update_password():
    try:
        data = request.get_json()
        if not data:
            return jsonify({"message": "No input data provided"}), 400

        current_password = data.get('currentPassword')
        new_password = data.get('newPassword')
        confirm_password = data.get('confirmPassword')

        if not current_password or not new_password or not confirm_password:
            return jsonify({"message": "All password fields are required"}), 400

        if new_password != confirm_password:
            return jsonify({"message": "New password and confirm password do not match"}), 400

        user_id = get_jwt_identity()
        user = Users.query.get(int(user_id))
        if not user:
            return jsonify({"message": "User not found"}), 404

        # Verify current password
        if not bcrypt.checkpw(current_password.encode('utf-8'), user.password_hash.encode('utf-8')):
            return jsonify({"message": "Current password is incorrect"}), 400

        # Hash and update new password
        hashed_pw = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        user.password_hash = hashed_pw
        db.session.commit()

        return jsonify({"message": "Password updated successfully"}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

@app.route('/check_contact', methods=['POST'])
def check_contact():
    try:
        data = request.json
        contact = data.get('contact')  # could be email or phone

        if not contact:
            return jsonify({"error": "Contact is required"}), 400

        # detect if it's email
        if "@" in contact:
            user = Users.query.filter_by(email=contact).first()
        else:
            user = Users.query.filter_by(phone=contact).first()

        if user:
            return jsonify({"exists": True, "phone": user.phone, "email": user.email}), 200
        else:
            return jsonify({"exists": False}), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/user_reports', methods=['GET'])
@jwt_required()
def get_user_reports():
    try:
        user_id = get_jwt_identity()  # from JWT
        print(f"Fetching reports for user ID: {user_id}")
        if not user_id:
            return jsonify({"error": "Invalid or missing token"}), 401

        # Step 1: Get all reports created by the user
        reports = Reports.query.filter_by(user_id=user_id).all()

        response = []
        for report in reports:
            incident = report.incident  # linked incident

            # Collect station IDs linked to the incident
            station_ids = [s.station_id for s in incident.stations]

            # Split media files into full URLs (only report's media)
            media_list = [
                f"https://{BASE_IP}{m.strip()}"
                for m in report.media.split(",")
            ] if report.media else []

            response.append({
                "report_id": report.id,
                "incident_id": incident.id,
                "incidentType": incident.incidentType,
                "subType": incident.subType,
                "location": incident.location,
                "processed_location": incident.processed_location,
                "incidentDescription": report.description or incident.incidentDescription or "",
                "incidentTime": report.incidentTime or incident.incidentTime,
                "status": incident.status,
                "is_deleted":report.is_deleted,
                "contactInfo": report.contactInfo or incident.contactInfo,
                "media": media_list,
                "created_at": report.reported_at.strftime("%Y-%m-%d %H:%M:%S"),
                "station_ids": station_ids
            })

        return jsonify(response), 200

    except Exception as e:
        print(f"Server error in user_reports: {e}")
        return jsonify({"error": str(e)}), 500
        
@app.route('/my_reports', methods=['GET'])
@jwt_required()
def get_reports():
    try:
        user_id = get_jwt_identity()
        if not user_id:
            return jsonify({"error": "Invalid or missing token"}), 401

        # Fetch user reports and related incidents
        user_reports = (
            db.session.query(Reports, Incidents)
            .join(Incidents, Reports.incident_id == Incidents.id)
            .filter(Reports.user_id == user_id)
            .all()
        )

        reports_list = []

        for report, incident in user_reports:
            # Fetch responders assigned to this incident
            responders = (
                db.session.query(Users, IncidentResponders)
                .join(IncidentResponders, Users.id == IncidentResponders.responder_id)
                .filter(IncidentResponders.incident_id == incident.id, IncidentResponders.status != "deleted")
                .all()
            )

            responder_list = []
            for user, assignment in responders:
                responder_list.append({
                    "responder_id": user.id,
                    "name": f"{user.firstName} {user.lastName}",
                    "status": assignment.status,  # matches IncidentResponders.status
                    "assigned_at": assignment.assigned_at.strftime("%Y-%m-%d %H:%M:%S") if assignment.assigned_at else None,
                    "completed_at": assignment.completed_at.strftime("%Y-%m-%d %H:%M:%S") if assignment.completed_at else None,
                })

            # Handle report media
            report_media = []
            if report.media:
                report_media = [
                    f"https://{BASE_IP}{m.strip()}"
                    for m in report.media.split(",")
                    if m.strip()
                ]

            reports_list.append({
                "report_id": report.id,
                "incident_id": report.incident_id,
                "incidentType": incident.incidentType,
                "subType": incident.subType,
                "contact": incident.contactInfo,
                "time": incident.incidentTime,
                "status": incident.status,
                "location": incident.location,
                "incidentDescription": incident.incidentDescription,
                "report_media": report_media,
                "responders": responder_list,  # match React Native field
                "is_delete": report.is_deleted,
            })

        return jsonify(reports_list), 200

    except Exception as e:
        print(f"Server error in /my_reports: {e}")
        return jsonify({"error": str(e)}), 500
@app.route("/delete_report/<int:report_id>", methods=["DELETE"])
@jwt_required()
def delete_report(report_id):
    user_id = get_jwt_identity()
    print(user_id , report_id)
    report = Reports.query.filter_by(id=report_id, user_id=user_id, is_deleted=False).first()
    print("reports" , report)
    if not report:
        return jsonify({"message": "Report not found or unauthorized"}), 404

    incident_id = report.incident_id
    incident = Incidents.query.get(incident_id)

    # Prevent deletion if responders are already assigned
    if incident and incident.status in ["ongoing", "completed"]:
        return jsonify({"message": "Cannot delete report. Responders already assigned."}), 400

    # Soft delete the report
    report.is_deleted = True
    db.session.commit()

    # Remove associated media files
    if report.media:
        media_files = report.media.split(",")
        for file_name in media_files:
            clean_name = file_name.lstrip("/")
            file_path = os.path.join(current_app.root_path, clean_name)
            if os.path.exists(file_path):
                try:
                    os.remove(file_path)
                except Exception as e:
                    print(f"Error deleting file {file_path}: {e}")

    # Check for remaining active reports
    remaining_reports = Reports.query.filter_by(incident_id=incident_id, is_deleted=False).all()

    if incident:
        if not remaining_reports:
            # No active reports left → close and clean incident
            incident.is_deleted = True
            incident.status = "cancelled"


            #delete responders 
            IncidentResponders.query.filter_by(incident_id=incident_id).delete()
            # Delete all responder assignments tied to this incident
            ResponderAssignments.query.filter_by(incident_id=incident_id).delete()
            #delete assigned stations
            IncidentStations.query.filter_by(incident_id=incident_id).delete()
            db.session.commit()
        else:
            # Update incident using first remaining active report
            new_owner = remaining_reports[0]
            incident.user_id = new_owner.user_id
            incident.incidentDescription = new_owner.description or incident.incidentDescription
            incident.media = new_owner.media or incident.media
            incident.location = new_owner.location or incident.location
            incident.incidentTime = new_owner.incidentTime or incident.incidentTime
            incident.contactInfo = new_owner.contactInfo or incident.contactInfo
            db.session.commit()

    return jsonify({"message": "Report deleted successfully"}), 200


@app.route('/incidents_graph', methods=['GET'])
def incidents_graph():
    try:
        basis = request.args.get('basis', 'day')  # day, month, year
        if basis not in ['day', 'month', 'year']:
            return jsonify({"error": "Invalid basis"}), 400

        # PostgreSQL date format
        if basis == 'day':
            format_str = 'YYYY-MM-DD'
        elif basis == 'month':
            format_str = 'YYYY-MM'
        else:  # year
            format_str = 'YYYY'

        results = db.session.query(
            func.to_char(Incidents.created_at, format_str).label('label'),
            func.count(Incidents.id).label('count')
        ).group_by(func.to_char(Incidents.created_at, format_str)
        ).order_by(func.to_char(Incidents.created_at, format_str)
        ).all()

        graph_data = [{"label": row.label, "count": row.count} for row in results]
        return jsonify(graph_data), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/incidents_statistics', methods=['GET'])
@jwt_required()
def get_incidents_statistics():
    try:
        results = db.session.query(
            Incidents.status.label('label'),
            func.count(Incidents.id).label('count')
        ).group_by(Incidents.status).all()

        statuses = ['pending', 'done', 'alert']
        statistics = {status: 0 for status in statuses}
        for row in results:
            statistics[row.label] = row.count

        formatted_statistics = [{"label": status, "count": count} for status, count in statistics.items()]

        return jsonify(formatted_statistics), 200

    except Exception as e:
        return jsonify({"error": str(e), "data": []}), 500

@app.route('/toggle_is_head', methods=['PUT'])
@jwt_required()
def toggle_is_head():
    data = request.json
    user_id = data.get('user_id')
    is_head = data.get('is_head')

    print("LOG", "userId", user_id, is_head)

    if user_id is None or is_head is None:
        return jsonify({"error": "Missing data"}), 400

    user = Users.query.get(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404

    user.is_head = bool(is_head)
    db.session.commit()

    # If the user is no longer a head, remove their incident links
    if not user.is_head:
        # Delete all incident responder records
        IncidentResponders.query.filter_by(responder_id=user_id).delete()

        # Delete all assignment records
        ResponderAssignments.query.filter_by(responder_id=user_id).delete()

        db.session.commit()

        print(f"Deleted incident responders and assignments for user {user_id}")

    return jsonify({
        "message": "User is_head updated",
        "user_id": user.id,
        "is_head": user.is_head
    })

@app.route('/incident_station_map', methods=['GET'])
@jwt_required()
def incident_station_map():
    try:
        incident_to_station_types = {
            "Theft": ["PNP", "BFP", "Rescuer", "Ambulance"],
            "Accident": ["PNP", "BFP", "Rescuer", "Ambulance"],
            "Fire": ["PNP", "BFP", "Rescuer", "Ambulance"],
            "Medical Emergency": ["PNP", "BFP", "Rescuer", "Ambulance"],
            "Natural Disaster": ["PNP", "BFP", "Rescuer", "Ambulance"],
            "Others": ["PNP", "BFP", "Rescuer", "Ambulance"],
        }
        mapping_with_ids = {}
        for incident, types in incident_to_station_types.items():
            stations = Stations.query.filter(Stations.type.in_(types)).all()
            mapping_with_ids[incident] = [
                {
                    "id": s.id,
                    "name": s.name,
                    "type": s.type,
                    "contact": s.contact,
                    "latitude": float(s.latitude),
                    "longitude": float(s.longitude)
                }
                for s in stations
            ]

        return jsonify(mapping_with_ids), 200
    except Exception as e:
        print(f"Error in /incident_station_map: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/stations', methods=['GET'])
@jwt_required()
def get_stations():
    try:
        stations = Stations.query.all()
        station_list = []
        for s in stations:
            station_list.append({
                "id": s.id,
                "station_id": s.station_id,
                "name": s.name,
                "address": s.address,
                "latitude": s.latitude,
                "longitude": s.longitude,
                "type": s.type,
                "contact": s.contact,
                "facebook": s.facebook
            })
        return jsonify(station_list), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

#add station route 
@app.route('/addstation', methods=['POST'])
@jwt_required()
def add_stations():
    data = request.get_json()

    # Validate all required fields including id
    required_fields = ['station_id', 'name', 'address', 'latitude', 'longitude', 'type']
    for field in required_fields:
        if field not in data or data[field] is None:
            return jsonify({"error": f"{field} is required"}), 400

    try:
        new_station = Stations(
            station_id= data['station_id'],
            name=data['name'],
            address=data['address'],
            latitude=float(data['latitude']),
            longitude=float(data['longitude']),
            type=data['type'],
            contact=data.get('contact'),
            facebook=data.get('facebook')
        )

        db.session.add(new_station)
        db.session.commit()

        return jsonify({"message": "Station added successfully", "id": new_station.station_id}), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

# Update a station
@app.route('/stations_update/<int:station_id>', methods=['PUT'])
@jwt_required()
def update_station(station_id):
    station = Stations.query.get_or_404(station_id)
    data = request.get_json()
    station.name = data.get('name', station.name)
    station.address = data.get('address', station.address)
    station.latitude = data.get('latitude', station.latitude)
    station.longitude = data.get('longitude', station.longitude)
    station.type = data.get('type', station.type)
    station.contact = data.get('contact', station.contact)
    station.facebook = data.get('facebook', station.facebook)
    db.session.commit()
    return jsonify({"message": "Station updated"}), 200

# Delete a station
@app.route('/stations_delete/<int:station_id>', methods=['DELETE'])
@jwt_required()
def delete_station(station_id):
    try:
        station = Stations.query.get_or_404(station_id)

        # 1. Check all linked incidents - prevent deletion if active
        links = IncidentStations.query.filter_by(station_id=station_id).all()
        for link in links:
            if link.incident.status != "done":
                return jsonify({"error": "Cannot delete station. Active incidents exist."}), 400

        # 2. Delete links in incident_stations
        IncidentStations.query.filter_by(station_id=station_id).delete()

        # 3. Reset users with this station_id
        users = Users.query.filter_by(station_id=station_id).all()
        for user in users:
            user.role = 'user'
            user.station_id = None
            
            # Delete responder location if it exists
            location = ResponderLocation.query.filter_by(user_id=user.id).first()
            if location:
                db.session.delete(location)

        # 4. Delete role requests linked to this station
        RoleRequests.query.filter_by(station_id=station_id).delete()

        # 5. Delete the station itself
        db.session.delete(station)
        db.session.commit()

        return jsonify({"message": "Station deleted successfully, users reset to role=user"}), 200

    except Exception as e:
        db.session.rollback()  # rollback in case of failure
        return jsonify({"error": str(e)}), 500

#update user role with station id for responder
@app.route('/update_user_role', methods=['PUT'])
@jwt_required()
def update_user_role():
    try:
        admin_id = get_jwt_identity()
        admin_user = Users.query.get(int(admin_id))

        if not admin_user or admin_user.role != 'admin':
            return jsonify({"error": "Unauthorized: Only admins can update roles"}), 403

        data = request.json
        user_id = data.get('user_id')
        new_role = data.get('role')
        station_id = data.get('station_id')  # NEW

        if not user_id or not new_role:
            return jsonify({"error": "Missing user_id or role"}), 400

        if new_role not in ['user', 'responder_head','responder_personnel', 'admin']:
            return jsonify({"error": "Invalid role"}), 400

        user = Users.query.get(int(user_id))
        if not user:
            return jsonify({"error": "User not found"}), 404

        # Update role
        user.role = new_role

        if new_role == "responder_head" or new_role == "responder_personnel":
            if not station_id:
                return jsonify({"error": "Responder must have a station_id"}), 400
            user.station_id = station_id
        else:
            # Clear station
            user.station_id = None

            # Delete responder location if exists
            location = ResponderLocation.query.filter_by(user_id=user.id).first()
            if location:
                db.session.delete(location)

        db.session.commit()

        return jsonify({
            "message": f"Role updated to {new_role} successfully",
            "station_id": user.station_id
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

# Delete a user and all related data
@app.route('/delete_user_full/<int:user_id>', methods=['DELETE'])
@jwt_required()
def delete_user_full(user_id):
    try:
        admin_id = get_jwt_identity()
        admin_user = Users.query.get(admin_id)
        if not admin_user or admin_user.role not in ["admin", "responder_head"]:
            return jsonify({"error": "Unauthorized"}), 403

        user = Users.query.get(user_id)
        if not user:
            return jsonify({"error": "User not found"}), 404

        # Delete responder location if exists
        responder_location = ResponderLocation.query.filter_by(user_id=user_id).all()
        if responder_location:
            db.session.delete(responder_location)

        # Delete FCM tokens
        fcm_tokens = Fcm_tokens.query.filter_by(user_id=user_id).all()
        for token in fcm_tokens:
            db.session.delete(token)

        # Delete role requests
        role_requests = RoleRequests.query.filter_by(user_id=user_id).all()
        for rr in role_requests:
            db.session.delete(rr)

        # Delete all incidents (this also deletes linked IncidentStations and Reports via cascade)
        user_incidents = Incidents.query.filter_by(user_id=user_id).all()
        for incident in user_incidents:
            db.session.delete(incident)

        # delete refresh tokens
        refresh_tokens = RefreshToken.query.filter_by(user_id=user_id).all()
        for tokens in refresh_tokens:
            db.session.delete(tokens)

        # Delete reports directly related to user (if any remain)
        user_reports = Reports.query.filter_by(user_id=user_id).all()
        for report in user_reports:
            db.session.delete(report)

        # Finally delete the user
        db.session.delete(user)

        db.session.commit()
        return jsonify({"message": "User and all related data deleted successfully"}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

@app.route('/submit_role_request', methods=['POST'])
@jwt_required()
def submit_role_request():
    try:
        user_id = get_jwt_identity()
        user = Users.query.get(int(user_id))

        if not user:
            return jsonify({"error": "User not found"}), 404

        # Get form data
        station_id = request.form.get('stationId')
        role_type = request.form.get('roleType', 'responder_personnel')  # NEW

        if not station_id:
            return jsonify({"error": "Station ID is required"}), 400

        # Check if station exists
        station = Stations.query.get(int(station_id))
        if not station:
            return jsonify({"error": "Station not found"}), 404

        # Handle file uploads
        id_card_front = request.files.get('idCardFront')
        id_card_back = request.files.get('idCardBack')
        selfie_with_id = request.files.get('selfieWithId')

        if not id_card_front or not id_card_back or not selfie_with_id:
            return jsonify({"error": "All files are required"}), 400

        # Generate unique filenames
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        id_card_front_filename = f"{timestamp}_idCardFront_{user_id}.webp"
        id_card_back_filename = f"{timestamp}_idCardBack_{user_id}.webp"
        selfie_with_id_filename = f"{timestamp}_selfieWithId_{user_id}.webp"

        # Save files
        id_card_front_path = os.path.join(app.config['Validate_id'], id_card_front_filename)
        id_card_back_path = os.path.join(app.config['Validate_id'], id_card_back_filename)
        selfie_with_id_path = os.path.join(app.config['Validate_id'], selfie_with_id_filename)

        id_card_front.save(id_card_front_path)
        id_card_back.save(id_card_back_path)
        selfie_with_id.save(selfie_with_id_path)

        # Create a new role request
        new_request = RoleRequests(
            user_id=user.id,
            station_id=station.id,
            id_card_front=id_card_front_filename,
            id_card_back=id_card_back_filename,
            selfie_with_id=selfie_with_id_filename,
            role_requested=role_type,   # NEW
            status='pending'
        )

        db.session.add(new_request)
        user.role_status = "pending"
        db.session.commit()

        return jsonify({
            "message": "Role request submitted successfully.",
            "role_type": role_type,
            "files": {
                "idCardFront": f"https://{BASE_IP}/validate_id/{id_card_front_filename}",
                "idCardBack": f"https://{BASE_IP}/validate_id/{id_card_back_filename}",
                "selfieWithId": f"https://{BASE_IP}/validate_id/{selfie_with_id_filename}"
            }
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

@app.route('/validate_role_request/<int:request_id>', methods=['PUT'])
@jwt_required()
def validate_role_request(request_id):
    try:
        admin_id = get_jwt_identity()
        admin_user = Users.query.get(admin_id)

        # Only admins can validate requests
        if not admin_user or admin_user.role not in ['admin', 'responder_head']:
            return jsonify({"error": "Unauthorized"}), 403


        role_request = RoleRequests.query.get(request_id)
        if not role_request:
            return jsonify({"error": "Role request not found"}), 404

        user = Users.query.get(role_request.user_id)
        if not user:
            return jsonify({"error": "User not found"}), 404

        data = request.json
        action = data.get('action')  # expected: 'accepted' or 'declined'

        if action not in ['accepted', 'declined']:
            return jsonify({"error": "Invalid action, must be 'accepted' or 'declined'"}), 400

        # Update request status
        role_request.status = action
        user.role_status = action
        db.session.commit()

        # If accepted → update user role and station
        if action == 'accepted':
            user.role = role_request.role_requested 
            user.station_id = role_request.station_id
        elif action == 'declined':
            user.role = 'user'
            user.station_id = None

        db.session.commit()

        return jsonify({"message": f"Role request {action} successfully"}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

@app.route('/role_requests_status', methods=['GET'])
@jwt_required()
def get_role_requests_status():
    try:
        user_id = get_jwt_identity()
        user = Users.query.get(user_id)

        if not user:
            return jsonify({"error": "User not found"}), 404

        if user.role == "admin":
            # Admin sees only requests for responder_head
            role_requests = RoleRequests.query.filter_by(role_requested="responder_head").all()

        elif user.role == "responder_head":
            # Responder head sees only responder_personnel requests for their station
            role_requests = RoleRequests.query.filter_by(
                station_id=user.station_id,
                role_requested="responder_personnel"
            ).all()

        else:
            return jsonify({"error": "Access denied"}), 403

        result = []
        for req in role_requests:
            result.append({
                "request_id": req.id,
                "user_id": req.user_id,
                "user_name": f"{req.user.firstName} {req.user.lastName}" if req.user else "Unknown",
                "station_id": req.station_id,
                "station_name": req.station.name if req.station else "Unknown",
                "role_requested": req.role_requested,
                "status": req.status,
                "id_card_front": f"https://{BASE_IP}/validate_id/{req.id_card_front}" if req.id_card_front else None,
                "id_card_back": f"https://{BASE_IP}/validate_id/{req.id_card_back}" if req.id_card_back else None,
                "selfie_with_id": f"https://{BASE_IP}/validate_id/{req.selfie_with_id}" if req.selfie_with_id else None,
                "created_at": req.created_at.strftime("%Y-%m-%d %H:%M:%S"),
                "updated_at": req.updated_at.strftime("%Y-%m-%d %H:%M:%S")
            })

        return jsonify(result), 200

    except Exception as e:
        print(f"Error fetching role request status: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/toggle_user_status/<int:user_id>', methods=['PUT'])
@jwt_required()  # Ensure this decorator is validating the token
def toggle_user_status(user_id):
    try:
        admin_id = get_jwt_identity()
        admin_user = Users.query.get(int(admin_id))
        print(f"Admin User ID: {admin_id}")  # Debugging log
        if not admin_user or admin_user.role not in ["admin", "responder_head"]:
            return jsonify({"error": "Unauthorized: Only admins can toggle user status"}), 403

        data = request.json
        new_status = data.get('status')

        if new_status not in ['active', 'inactive']:
            return jsonify({"error": "Invalid status"}), 400

        user = Users.query.get(user_id)
        if not user:
            return jsonify({"error": "User not found"}), 404

        user.status = new_status
        db.session.commit()

        return jsonify({"message": f"User status updated to {new_status} successfully"}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

@app.route('/delete_user/<int:user_id>', methods=['DELETE'])
@jwt_required()
def delete_user(user_id):
    try:
        admin_id = get_jwt_identity()
        admin_user = Users.query.get(int(admin_id))

        if not admin_user or admin_user.role not in ["admin", "responder_head"]:
            return jsonify({"error": "Unauthorized: Only admins can trash users"}), 403

        user = Users.query.get(user_id)
        if not user:
            return jsonify({"error": "User not found"}), 404

        # Mark the user as trashed
        user.is_trashed = True
        user.status = 'inactive'  # Set status to inactive when trashed

        # Trash associated incidents
        Incidents.query.filter_by(user_id=user_id, is_trashed=False).update({"is_trashed": True})

        db.session.commit()

        return jsonify({"message": "User and associated incidents trashed successfully"}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

@app.route('/untrash_user/<int:user_id>', methods=['PUT'])
@jwt_required()
def untrash_user(user_id):
    try:
        admin_id = get_jwt_identity()
        admin_user = Users.query.get(int(admin_id))

        if not admin_user or admin_user.role not in ["admin", "responder_head"]:
            return jsonify({"error": "Unauthorized: Only admins can untrash users"}), 403

        user = Users.query.get(user_id)
        if not user or not user.is_trashed:
            return jsonify({"error": "User not found or not trashed"}), 404

        # Untrash the user
        user.is_trashed = False
        user.status = 'active'  # Set status to active when untrashed

        # Untrash associated incidents
        Incidents.query.filter_by(user_id=user_id, is_trashed=True).update({"is_trashed": False})

        db.session.commit()

        return jsonify({"message": "User and associated incidents untrashed successfully"}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

@app.route('/update_incident_status/<int:incident_id>', methods=['PUT'])
@jwt_required()
def update_incident_status(incident_id):
    try:
        user_id = get_jwt_identity()
        data = request.json
        manual_status = data.get('status')

        # Validate status
        valid_statuses = ['alert', 'ongoing', 'done']
        if manual_status and manual_status not in valid_statuses:
            return jsonify({"error": "Invalid status"}), 400

        incident = Incidents.query.get(incident_id)
        if not incident:
            return jsonify({"error": "Incident not found"}), 404

        # --- STEP 1: Update or create IncidentResponder ---
        responder = IncidentResponders.query.filter_by(
            incident_id=incident_id, responder_id=user_id
        ).first()

        if responder:
            if manual_status:
                responder.status = manual_status
            responder.updated_at = db.func.current_timestamp()
        else:
            responder = IncidentResponders(
                incident_id=incident_id,
                responder_id=user_id,
                status=manual_status or 'pending'
            )
            db.session.add(responder)

        # --- STEP 2: Update or create ResponderAssignment ---
        assignment = ResponderAssignments.query.filter_by(
            incident_id=incident_id, responder_id=user_id
        ).first()

        if assignment:
            if manual_status == "done":
                assignment.assignment_status = "done"
                assignment.responder_status = "completed"
                assignment.unassigned_at = db.func.current_timestamp()
            elif manual_status == "ongoing":
                assignment.assignment_status = "assigned"
                assignment.responder_status = "active"
                assignment.assigned_at = db.func.current_timestamp()
            elif manual_status == "alert":
                assignment.assignment_status = "assigned"
                assignment.responder_status = "pending"
        else:
            assignment_status = "assigned"
            responder_status = "pending"
            assigned_at = db.func.current_timestamp()
            unassigned_at = None

            if manual_status == "done":
                assignment_status = "done"
                responder_status = "completed"
                assigned_at = None
                unassigned_at = db.func.current_timestamp()
            elif manual_status == "ongoing":
                assignment_status = "assigned"
                responder_status = "active"

            new_assignment = ResponderAssignments(
                incident_id=incident_id,
                responder_id=user_id,
                assignment_status=assignment_status,
                responder_status=responder_status,
                assigned_at=assigned_at,
                unassigned_at=unassigned_at
            )
            db.session.add(new_assignment)

        db.session.commit()

        # --- STEP 3: Auto-update incident status ---
        all_responders = IncidentResponders.query.filter_by(incident_id=incident_id).all()
        active = [r for r in all_responders if r.status in ("pending", "incoming", "ongoing")]
        done = [r for r in all_responders if r.status == "done"]
        deleted = [r for r in all_responders if r.status == "deleted"]

        if len(all_responders) == 0 or len(active) == 0:
            incident.status = "alert"
        elif len(active) > 0:
            incident.status = "ongoing"
        if len(done) > 0 and len(done) + len(deleted) == len(all_responders):
            incident.status = "done"

        db.session.commit()

        return jsonify({
            "message": f"Incident status auto-updated to {incident.status}",
            "incident_status": incident.status
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

#server check for network testing 
@app.route('/upload_test', methods=['POST'])
@jwt_required()
def upload_test():
    try:
        user_id = get_jwt_identity()
        if not user_id:
            return jsonify({"error": "Unauthorized"}), 401

        data = request.json
        if not data or "ping" not in data:
            return jsonify({"error": "Invalid payload"}), 400

        return jsonify({"success": True, "message": "Server reachable"}), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/incident/<int:incident_id>/accepted_responders', methods=['GET'])
@jwt_required()
def get_accepted_responders(incident_id):
    links = IncidentStations.query.filter_by(incident_id=incident_id).all()
    if not links:
        return jsonify({"message": "No stations linked to this incident"}), 404

    response_data = []

    for link in links:
        station = Stations.query.get(link.station_id)
        if not station:
            continue

        accepted_responders = (
            db.session.query(
                Users.id.label("responder_id"),
                Users.firstName,
                Users.lastName,
                Users.role,
                Users.status,
                Users.is_head,
                ResponderAssignments.responder_status,
                ResponderLocation.latitude,
                ResponderLocation.longitude,
                ResponderLocation.updated_at
            )
            .join(ResponderAssignments, Users.id == ResponderAssignments.responder_id)
            .outerjoin(ResponderLocation, Users.id == ResponderLocation.user_id)
            .filter(
                ResponderAssignments.incident_id == incident_id,
                ResponderAssignments.assignment_status == "assigned",
                ResponderAssignments.responder_status != "pending",
                Users.station_id == station.id,
                db.or_(
                    Users.role == "responder_head",
                    db.and_(Users.role == "responder_personnel", Users.is_head == True)
                )
            )
            .all()
        )

        responders_list = []
        for r in accepted_responders:
            responders_list.append({
                "id": r.responder_id,
                "firstName": r.firstName,
                "lastName": r.lastName,
                "role": r.role,
                "status": r.status,
                "is_head": r.is_head,
                "responder_status": r.responder_status,
                "latitude": r.latitude,
                "longitude": r.longitude,
                "updated_at": r.updated_at.isoformat() if r.updated_at else None
            })

        response_data.append({
            "station_id": station.id,
            "station_name": station.name,
            "station_type": station.type,
            "responders": responders_list
        })

    return jsonify({
        "incident_id": incident_id,
        "stations": response_data
    }), 200

# Enable CORS for all responses
@app.after_request
def add_cors_headers(response):
    response.headers['Access-Control-Allow-Origin'] = '*'
    response.headers['Access-Control-Allow-Headers'] = 'Content-Type, Authorization'
    response.headers['Access-Control-Allow-Methods'] = 'GET, POST, PUT, DELETE, INSERT'
    response.headers['Connection'] = 'close'  # Add connection header
    return response

if __name__ == '__main__':
    with app.app_context():
        db.create_all()  # Create database tables, including the new columns in Users
    socketio.run(app, debug=True, host="127.0.0.1", port=5000) #"0.0.0.0"
