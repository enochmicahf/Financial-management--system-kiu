from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models.payment import Payment, db
from models.student import User
from datetime import datetime

bp = Blueprint('payment', __name__, url_prefix='/api/payment')

@bp.route('/initiate', methods=['POST'])
@jwt_required()
def initiate():
    user_id = get_jwt_identity()
    data = request.get_json()
    # In real app, integrate with mobile money API
    payment = Payment(
        user_id=user_id,
        amount=data['amount'],
        currency=data.get('currency', 'UGX'),
        method=data['method'],
        reference=f"REF{datetime.utcnow().timestamp()}"
    )
    db.session.add(payment)
    db.session.commit()
    return jsonify({'success': True, 'reference': payment.reference})

@bp.route('/pending', methods=['GET'])
@jwt_required()
def pending_payments():
    # Finance admin only
    user_id = get_jwt_identity()
    admin = User.query.get(user_id)
    if admin.role not in ['finance', 'system']:
        return jsonify({'error': 'Unauthorized'}), 403
    
    pending = Payment.query.filter_by(status='pending').all()
    return jsonify([{
        'id': p.id,
        'student_name': p.user.name,
        'amount': p.amount,
        'method': p.method,
        'date': p.created_at.strftime('%Y-%m-%d')
    } for p in pending])

@bp.route('/verify/<int:payment_id>', methods=['POST'])
@jwt_required()
def verify(payment_id):
    user_id = get_jwt_identity()
    admin = User.query.get(user_id)
    if admin.role not in ['finance', 'system']:
        return jsonify({'error': 'Unauthorized'}), 403
    
    payment = Payment.query.get(payment_id)
    if not payment:
        return jsonify({'error': 'Payment not found'}), 404
    
    payment.status = 'verified'
    payment.verified_at = datetime.utcnow()
    db.session.commit()
    return jsonify({'success': True})