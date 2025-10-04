from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json

db = SQLAlchemy()

class Service(db.Model):
    __tablename__ = 'services'
    
    id = db.Column(db.Integer, primary_key=True)
    service_id = db.Column(db.String(50), unique=True, nullable=False)  # e.g., 'google-drive', 'facebook'
    name = db.Column(db.String(100), nullable=False)
    name_ar = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50), nullable=False)  # 'google', 'social', 'cms', 'ecommerce'
    is_connected = db.Column(db.Boolean, default=False)
    credentials = db.Column(db.Text)  # JSON string for storing encrypted credentials
    settings = db.Column(db.Text)  # JSON string for service-specific settings
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'service_id': self.service_id,
            'name': self.name,
            'name_ar': self.name_ar,
            'category': self.category,
            'is_connected': self.is_connected,
            'settings': json.loads(self.settings) if self.settings else {},
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }
    
    def set_credentials(self, credentials_dict):
        """Store credentials as JSON (should be encrypted in production)"""
        self.credentials = json.dumps(credentials_dict)
    
    def get_credentials(self):
        """Retrieve credentials from JSON (should be decrypted in production)"""
        return json.loads(self.credentials) if self.credentials else {}
    
    def set_settings(self, settings_dict):
        """Store settings as JSON"""
        self.settings = json.dumps(settings_dict)
    
    def get_settings(self):
        """Retrieve settings from JSON"""
        return json.loads(self.settings) if self.settings else {}


class AutomationTask(db.Model):
    __tablename__ = 'automation_tasks'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    source_service = db.Column(db.String(50), nullable=False)
    target_services = db.Column(db.Text)  # JSON array of target service IDs
    trigger_type = db.Column(db.String(50), nullable=False)  # 'schedule', 'event', 'manual'
    trigger_config = db.Column(db.Text)  # JSON configuration for trigger
    action_config = db.Column(db.Text)  # JSON configuration for actions
    is_active = db.Column(db.Boolean, default=True)
    last_run = db.Column(db.DateTime)
    next_run = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'source_service': self.source_service,
            'target_services': json.loads(self.target_services) if self.target_services else [],
            'trigger_type': self.trigger_type,
            'trigger_config': json.loads(self.trigger_config) if self.trigger_config else {},
            'action_config': json.loads(self.action_config) if self.action_config else {},
            'is_active': self.is_active,
            'last_run': self.last_run.isoformat() if self.last_run else None,
            'next_run': self.next_run.isoformat() if self.next_run else None,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }


class ActivityLog(db.Model):
    __tablename__ = 'activity_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    service_id = db.Column(db.String(50), nullable=False)
    action = db.Column(db.String(200), nullable=False)
    status = db.Column(db.String(20), nullable=False)  # 'success', 'error', 'pending'
    details = db.Column(db.Text)  # JSON string with additional details
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'service_id': self.service_id,
            'action': self.action,
            'status': self.status,
            'details': json.loads(self.details) if self.details else {},
            'created_at': self.created_at.isoformat()
        }
