from extensions import db
from flask_login import UserMixin
from datetime import datetime
import json

class Hospital(UserMixin, db.Model):
    __tablename__ = 'hospitals'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(200), nullable=False)
    contact = db.Column(db.String(20), nullable=False)  # Add contact field
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    inventory = db.Column(db.Text, default='{}')  # JSON string
    
    def get_inventory(self):
        return json.loads(self.inventory)
    
    def set_inventory(self, inventory_dict):
        self.inventory = json.dumps(inventory_dict)
    
    def update_blood_stock(self, blood_group, units):
        inventory = self.get_inventory()
        inventory[blood_group] = inventory.get(blood_group, 0) + units
        self.set_inventory(inventory)

class Donor(UserMixin, db.Model):
    __tablename__ = 'donors'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    blood_group = db.Column(db.String(3), nullable=False)
    location = db.Column(db.String(200), nullable=False)
    contact = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(120), nullable=True)
    password = db.Column(db.String(255), nullable=True)
    availability = db.Column(db.Boolean, default=True)
    donations_count = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Patient(UserMixin, db.Model):
    __tablename__ = 'patients'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    blood_group = db.Column(db.String(3), nullable=False)
    location = db.Column(db.String(200), nullable=False)
    contact = db.Column(db.String(20), nullable=False)
    gender = db.Column(db.String(10), nullable=True)
    age = db.Column(db.Integer, nullable=True)
    problem = db.Column(db.String(255), nullable=True)
    district = db.Column(db.String(100), nullable=True)
    state = db.Column(db.String(100), nullable=True)
    hospital_id = db.Column(db.Integer, db.ForeignKey('hospitals.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    hospital = db.relationship('Hospital', backref='patients')

class BloodRequest(db.Model):
    __tablename__ = 'requests'
    
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.id'), nullable=False)
    hospital_id = db.Column(db.Integer, db.ForeignKey('hospitals.id'), nullable=True)
    blood_group = db.Column(db.String(3), nullable=False)
    urgency = db.Column(db.String(20), default='normal')  # normal, urgent, emergency
    status = db.Column(db.String(20), default='pending')  # pending, fulfilled, cancelled
    units_needed = db.Column(db.Integer, default=1)
    request_code = db.Column(db.String(50), nullable=True)
    patient_gender = db.Column(db.String(10), nullable=True)
    patient_age = db.Column(db.Integer, nullable=True)
    patient_problem = db.Column(db.String(255), nullable=True)
    contact_name = db.Column(db.String(100), nullable=True)
    contact_phone = db.Column(db.String(20), nullable=True)
    district = db.Column(db.String(100), nullable=True)
    state = db.Column(db.String(100), nullable=True)
    requested_date_text = db.Column(db.String(100), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    patient = db.relationship('Patient', backref='requests')
    hospital = db.relationship('Hospital', backref='requests')

class DonorAcceptance(db.Model):
    __tablename__ = 'donor_acceptances'

    id = db.Column(db.Integer, primary_key=True)
    donor_id = db.Column(db.Integer, db.ForeignKey('donors.id'), nullable=False)
    request_id = db.Column(db.Integer, db.ForeignKey('requests.id'), nullable=False)
    accepted_at = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default='accepted')  # accepted, completed, cancelled
    note = db.Column(db.Text, nullable=True)
    units_donated = db.Column(db.Integer, nullable=True)  # How many units this donor actually donated
    completed_at = db.Column(db.DateTime, nullable=True)  # When hospital marked as completed

    donor = db.relationship('Donor', backref='acceptances')
    request = db.relationship('BloodRequest', backref='acceptances')

class BloodTransfer(db.Model):
    __tablename__ = 'transfers'
    
    id = db.Column(db.Integer, primary_key=True)
    from_hospital_id = db.Column(db.Integer, db.ForeignKey('hospitals.id'), nullable=False)
    to_hospital_id = db.Column(db.Integer, db.ForeignKey('hospitals.id'), nullable=False)
    blood_group = db.Column(db.String(3), nullable=False)
    units = db.Column(db.Integer, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default='pending')  # pending, completed, cancelled
    
    from_hospital = db.relationship('Hospital', foreign_keys=[from_hospital_id])
    to_hospital = db.relationship('Hospital', foreign_keys=[to_hospital_id])

class DonorAlert(db.Model):
    __tablename__ = 'donor_alerts'
    
    id = db.Column(db.Integer, primary_key=True)
    donor_id = db.Column(db.Integer, db.ForeignKey('donors.id'), nullable=True)  # Nullable for hospital requests
    request_id = db.Column(db.Integer, db.ForeignKey('requests.id'), nullable=True)  # Nullable for direct requests
    hospital_id = db.Column(db.Integer, db.ForeignKey('hospitals.id'), nullable=True)  # For hospital requests
    message = db.Column(db.Text, nullable=False)
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    donor = db.relationship('Donor', backref='alerts')
    request = db.relationship('BloodRequest', backref='alerts')
    hospital = db.relationship('Hospital', backref='alerts')
