from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models.student import User, FeeStructure
from models.payment import Payment, db
from datetime import datetime

bp = Blueprint('student', __name__, url_prefix='/api/student')

@bp.route('/dashboard', methods=['GET'])
@jwt_required()
def dashboard():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    if not user or user.role != 'student':
        return jsonify({'error': 'Unauthorized'}), 403
    
    # For simplicity, we use a fixed balance; in reality it would be computed from payments
    # We'll store a balance field in User or compute from payments
    # Here we just return mock data
    return jsonify({
        'name': user.name,
        'student_id': user.student_id,
        'program': user.program,
        'balance': 1250000,
        'late_penalty': 0,
        'recent_payments': [
            {'date': '2026-02-10', 'ref': 'TX123456', 'amount': 500000, 'method': 'MTN', 'status': 'verified'},
            {'date': '2026-01-15', 'ref': 'TX123455', 'amount': 200000, 'method': 'Airtel', 'status': 'verified'}
        ],
        'notifications': [
            {'message': 'Fee deadline 30th March 2026. Late penalty UGX 60,000 applies.'},
            {'message': 'Your exam card is ready for download.'}
        ]
    })

@bp.route('/fee-structure', methods=['GET'])
@jwt_required()
def fee_structure():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': 'Unauthorized'}), 403
    
    fee = FeeStructure.query.filter_by(program=user.program).first()
    if not fee:
        return jsonify({'error': 'Fee structure not found'}), 404
    
    return jsonify({
        'program': fee.program,
        'tuition': fee.tuition,
        'functional': fee.functional,
        'other': {
            'application': 50000,
            'freshers_gown': 50000,
            'research_masters': 1000000,
            'research_phd': 1200000
        }
    })

@bp.route('/exam-card', methods=['GET'])
@jwt_required()
def exam_card():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    # In real app, check if balance cleared
    cleared = True  # mock
    return jsonify({
        'cleared': cleared,
        'qr_data': f'KIU-{user.student_id}-2026' if cleared else None
    })

@bp.route('/upload-proof', methods=['POST'])
@jwt_required()
def upload_proof():
    # Handle file upload – not implemented in this example
    return jsonify({'success': True, 'message': 'File uploaded'})