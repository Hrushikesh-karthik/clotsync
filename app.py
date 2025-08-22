from flask import Flask, render_template, request, jsonify, redirect, url_for, flash, session
from flask_login import UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import json
from datetime import datetime
import os
from dotenv import load_dotenv

# Load environment variables from .env if present
load_dotenv()

app = Flask(__name__)

# Secrets & DB from environment (fallback to defaults for dev)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-me')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get(
    'DATABASE_URL',
    "mysql+pymysql://root:KARTHIK%402004@localhost/clotsync"
)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize extensions
from extensions import db, login_manager
db.init_app(app)
login_manager.init_app(app)
login_manager.login_view = None  # We'll route dynamically per endpoint

# Import models and routes after db is initialized
from models import Hospital, Patient, Donor
from routes import *

@login_manager.user_loader
def load_user(user_id):
    # Check if user is hospital or patient
    hospital = Hospital.query.get(int(user_id))
    if hospital:
        return hospital
    patient = Patient.query.get(int(user_id))
    if patient:
        return patient
    donor = Donor.query.get(int(user_id))
    if donor:
        return donor
    return None

@login_manager.unauthorized_handler
def handle_unauthorized():
    # Dynamic redirect based on path
    path = request.path or ''
    try:
        if path.startswith('/hospital') or path in ['/update_inventory', '/transfer_blood'] or path.startswith('/get_inventory'):
            return redirect(url_for('login_hospital'))
        if path.startswith('/donor') or path.startswith('/api/donor'):
            return redirect(url_for('login_donor'))
        # Default: send to home or patient portal
        return redirect(url_for('index'))
    except Exception:
        return redirect(url_for('index'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
