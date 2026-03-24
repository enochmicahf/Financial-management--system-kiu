from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from models.student import User, db
from datetime import timedelta

bp = Blueprint('auth', __name__, url_prefix='/api/auth')

@bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')
    role = data.get('role')
    
    user = User.query.filter_by(email=email).first()
    if not user or not user.verify_password(password) or user.role != role:
        return jsonify({'error': 'Invalid credentials'}), 401
    
    # Mock 2FA – in real app send code via email/SMS
    # Here we simply return a temporary token indicating 2FA required
    access_token = create_access_token(identity=str(user.id), expires_delta=timedelta(minutes=5))
    return jsonify({
        'success': True,
        'token': access_token,
        'first_login': user.first_login,
        'role': user.role
    })

@bp.route('/verify-2fa', methods=['POST'])
@jwt_required()
def verify_2fa():
    data = request.get_json()
    code = data.get('code')
    # Mock: any 6-digit code works
    if len(code) != 6 or not code.isdigit():
        return jsonify({'error': 'Invalid code'}), 400
    
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    # Issue final access token
    access_token = create_access_token(identity=str(user.id), expires_delta=timedelta(hours=2))
    return jsonify({
        'success': True,
        'token': access_token,
        'user': {
            'id': user.id,
            'name': user.name,
            'email': user.email,
            'role': user.role,
            'student_id': user.student_id,
            'program': user.program,
            'first_login': user.first_login
        }
    })

@bp.route('/change-password', methods=['POST'])
@jwt_required()
def change_password():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    data = request.get_json()
    new_password = data.get('new_password')
    if len(new_password) < 6:
        return jsonify({'error': 'Password too short'}), 400
    
    user.password = new_password
    user.first_login = False
    db.session.commit()
    return jsonify({'success': True})