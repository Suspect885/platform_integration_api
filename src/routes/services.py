from flask import Blueprint, request, jsonify
from src.models.service import db, Service, AutomationTask, ActivityLog
from datetime import datetime
import json

services_bp = Blueprint('services', __name__)

# Default services configuration
DEFAULT_SERVICES = [
    {
        'service_id': 'google-drive',
        'name': 'Google Drive',
        'name_ar': 'جوجل درايف',
        'category': 'google'
    },
    {
        'service_id': 'google-calendar',
        'name': 'Google Calendar',
        'name_ar': 'جوجل كالندر',
        'category': 'google'
    },
    {
        'service_id': 'gmail',
        'name': 'Gmail',
        'name_ar': 'جيميل',
        'category': 'google'
    },
    {
        'service_id': 'youtube',
        'name': 'YouTube',
        'name_ar': 'يوتيوب',
        'category': 'google'
    },
    {
        'service_id': 'google-analytics',
        'name': 'Google Analytics',
        'name_ar': 'جوجل أناليتكس',
        'category': 'google'
    },
    {
        'service_id': 'facebook',
        'name': 'Facebook',
        'name_ar': 'فيسبوك',
        'category': 'social'
    },
    {
        'service_id': 'instagram',
        'name': 'Instagram',
        'name_ar': 'إنستغرام',
        'category': 'social'
    },
    {
        'service_id': 'twitter',
        'name': 'X (Twitter)',
        'name_ar': 'إكس (تويتر)',
        'category': 'social'
    },
    {
        'service_id': 'linkedin',
        'name': 'LinkedIn',
        'name_ar': 'لينكد إن',
        'category': 'social'
    },
    {
        'service_id': 'wordpress',
        'name': 'WordPress',
        'name_ar': 'ووردبريس',
        'category': 'cms'
    },
    {
        'service_id': 'shopify',
        'name': 'Shopify',
        'name_ar': 'شوبيفاي',
        'category': 'ecommerce'
    }
]

@services_bp.route('/services', methods=['GET'])
def get_services():
    """Get all available services"""
    try:
        # Initialize default services if not exists
        for service_data in DEFAULT_SERVICES:
            existing_service = Service.query.filter_by(service_id=service_data['service_id']).first()
            if not existing_service:
                service = Service(
                    service_id=service_data['service_id'],
                    name=service_data['name'],
                    name_ar=service_data['name_ar'],
                    category=service_data['category']
                )
                db.session.add(service)
        
        db.session.commit()
        
        # Get all services
        services = Service.query.all()
        return jsonify({
            'success': True,
            'services': [service.to_dict() for service in services]
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@services_bp.route('/services/<service_id>/connect', methods=['POST'])
def connect_service(service_id):
    """Connect a service with credentials"""
    try:
        data = request.get_json()
        credentials = data.get('credentials', {})
        settings = data.get('settings', {})
        
        service = Service.query.filter_by(service_id=service_id).first()
        if not service:
            return jsonify({
                'success': False,
                'error': 'Service not found'
            }), 404
        
        # Store credentials (should be encrypted in production)
        service.set_credentials(credentials)
        service.set_settings(settings)
        service.is_connected = True
        service.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        # Log the connection
        log = ActivityLog(
            service_id=service_id,
            action=f'Connected to {service.name}',
            status='success',
            details=json.dumps({'timestamp': datetime.utcnow().isoformat()})
        )
        db.session.add(log)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'Successfully connected to {service.name}',
            'service': service.to_dict()
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@services_bp.route('/services/<service_id>/disconnect', methods=['POST'])
def disconnect_service(service_id):
    """Disconnect a service"""
    try:
        service = Service.query.filter_by(service_id=service_id).first()
        if not service:
            return jsonify({
                'success': False,
                'error': 'Service not found'
            }), 404
        
        service.is_connected = False
        service.credentials = None
        service.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        # Log the disconnection
        log = ActivityLog(
            service_id=service_id,
            action=f'Disconnected from {service.name}',
            status='success',
            details=json.dumps({'timestamp': datetime.utcnow().isoformat()})
        )
        db.session.add(log)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'Successfully disconnected from {service.name}',
            'service': service.to_dict()
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@services_bp.route('/dashboard/stats', methods=['GET'])
def get_dashboard_stats():
    """Get dashboard statistics"""
    try:
        total_services = Service.query.count()
        connected_services = Service.query.filter_by(is_connected=True).count()
        automation_tasks = AutomationTask.query.filter_by(is_active=True).count()
        recent_activities = ActivityLog.query.order_by(ActivityLog.created_at.desc()).limit(10).all()
        
        # Mock data for demonstration
        stats = {
            'connected_services': connected_services,
            'total_services': total_services,
            'automation_tasks': automation_tasks,
            'data_synced': 1200,  # Mock data
            'time_saved': 45  # Mock data in hours
        }
        
        return jsonify({
            'success': True,
            'stats': stats,
            'recent_activities': [activity.to_dict() for activity in recent_activities]
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@services_bp.route('/automation/tasks', methods=['GET'])
def get_automation_tasks():
    """Get all automation tasks"""
    try:
        tasks = AutomationTask.query.all()
        return jsonify({
            'success': True,
            'tasks': [task.to_dict() for task in tasks]
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@services_bp.route('/automation/tasks', methods=['POST'])
def create_automation_task():
    """Create a new automation task"""
    try:
        data = request.get_json()
        
        task = AutomationTask(
            name=data.get('name'),
            description=data.get('description'),
            source_service=data.get('source_service'),
            target_services=json.dumps(data.get('target_services', [])),
            trigger_type=data.get('trigger_type'),
            trigger_config=json.dumps(data.get('trigger_config', {})),
            action_config=json.dumps(data.get('action_config', {}))
        )
        
        db.session.add(task)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Automation task created successfully',
            'task': task.to_dict()
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@services_bp.route('/activities', methods=['GET'])
def get_activities():
    """Get recent activities"""
    try:
        limit = request.args.get('limit', 20, type=int)
        activities = ActivityLog.query.order_by(ActivityLog.created_at.desc()).limit(limit).all()
        
        return jsonify({
            'success': True,
            'activities': [activity.to_dict() for activity in activities]
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
