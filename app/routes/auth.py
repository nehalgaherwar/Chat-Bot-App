from flask import Blueprint, render_template, request, redirect, url_for, jsonify, session, current_app
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from app.models.user import User

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """Register a new user"""
    if request.method == 'POST':
        data = request.get_json() if request.is_json else request.form
        username = data.get('username', '').strip()
        email = data.get('email', '').strip()
        password = data.get('password', '')
        confirm_password = data.get('confirm_password', '')
        
        # Validation
        if not username or not email or not password:
            return jsonify({'success': False, 'message': 'All fields are required'}), 400
        
        if password != confirm_password:
            return jsonify({'success': False, 'message': 'Passwords do not match'}), 400
        
        if len(password) < 6:
            return jsonify({'success': False, 'message': 'Password must be at least 6 characters'}), 400
        
        # Check if user already exists
        if User.query.filter_by(username=username).first():
            return jsonify({'success': False, 'message': 'Username already exists'}), 400
        
        if User.query.filter_by(email=email).first():
            return jsonify({'success': False, 'message': 'Email already registered'}), 400
        
        # Create new user
        user = User(username=username, email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        
        if request.is_json:
            return jsonify({'success': True, 'message': 'Registration successful. Please log in.'}), 201
        return redirect(url_for('auth.login'))
    
    return render_template('register.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    
    if request.method == 'POST':
        data = request.get_json() if request.is_json else request.form
        username = data.get('username', '').strip()
        password = data.get('password', '')
        remember = data.get('remember', False)
        
        if not username or not password:
            return jsonify({'success': False, 'message': 'Username and password required'}), 400
        
        user = User.query.filter_by(username=username).first()
        
        if user is None or not user.check_password(password):
            return jsonify({'success': False, 'message': 'Invalid username or password'}), 401
        
        login_user(user, remember=remember)
        user.status = 'online'
        db.session.commit()
        
        if request.is_json:
            return jsonify({'success': True, 'message': 'Login successful'}), 200
        return redirect(url_for('main.dashboard'))
    
    return render_template('login.html')

@auth_bp.route('/logout')
@login_required
def logout():
    """User logout"""
    current_user.status = 'offline'
    db.session.commit()
    logout_user()
    return redirect(url_for('auth.login'))

@auth_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    """User profile management"""
    if request.method == 'POST':
        data = request.get_json() if request.is_json else request.form
        
        current_user.bio = data.get('bio', current_user.bio)
        
        if 'password' in data and data.get('password'):
            current_user.set_password(data.get('password'))
        
        db.session.commit()
        
        if request.is_json:
            return jsonify({'success': True, 'message': 'Profile updated', 'user': current_user.to_dict()}), 200
        return redirect(url_for('main.dashboard'))
    
    if request.is_json:
        return jsonify(current_user.to_dict()), 200
    return render_template('profile.html', user=current_user)

@auth_bp.route('/profile/status/<status>')
@login_required
def update_status(status):
    """Update user status"""
    if status in ['online', 'offline', 'away']:
        current_user.status = status
        db.session.commit()
        return jsonify({'success': True, 'status': status}), 200
    return jsonify({'success': False, 'message': 'Invalid status'}), 400
