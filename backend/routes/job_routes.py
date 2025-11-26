from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from celery_worker import export_user_reservations

job_bp = Blueprint('job', __name__, url_prefix='/api/job')

@job_bp.route('/export-csv', methods=['POST'])
@jwt_required()
def trigger_export():
    current_user_id = get_jwt_identity()
    
    try:
        task = export_user_reservations.delay(current_user_id)
        
        return jsonify({
            'message': 'Export task started',
            'task_id': task.id
        }), 202
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@job_bp.route('/export-status/<task_id>', methods=['GET'])
@jwt_required()
def get_export_status(task_id):
    try:
        from celery_worker import celery_app
        task = celery_app.AsyncResult(task_id)
        
        if task.state == 'PENDING':
            response = {
                'state': task.state,
                'status': 'Task is waiting to be executed'
            }
        elif task.state == 'SUCCESS':
            response = {
                'state': task.state,
                'result': task.result
            }
        elif task.state == 'FAILURE':
            response = {
                'state': task.state,
                'error': str(task.info)
            }
        else:
            response = {
                'state': task.state,
                'status': 'Task is being processed'
            }
        
        return jsonify(response), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
