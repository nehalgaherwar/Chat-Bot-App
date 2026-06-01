from flask import Blueprint, render_template, jsonify
from flask_login import login_required, current_user
from app import db
from app.models.user import User
from app.models.group import Group
from app.models.message import Message

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    """Home page"""
    if current_user.is_authenticated:
        return render_template('dashboard.html')
    return render_template('index.html')

@main_bp.route('/dashboard')
@login_required
def dashboard():
    """Main dashboard"""
    return render_template('dashboard.html')

@main_bp.route('/api/users')
@login_required
def get_users():
    """Get all users except current user"""
    users = User.query.filter(User.id != current_user.id).all()
    return jsonify([user.to_dict() for user in users]), 200

@main_bp.route('/api/groups')
@login_required
def get_user_groups():
    """Get groups user is member of"""
    groups = current_user.groups.all()
    return jsonify([group.to_dict() for group in groups]), 200

@main_bp.route('/api/recent-chats')
@login_required
def get_recent_chats():
    """Get recent direct message conversations"""
    # Get unique users with recent messages
    messages = Message.query.filter(
        db.or_(
            Message.sender_id == current_user.id,
            Message.recipient_id == current_user.id
        ),
        Message.recipient_id != None
    ).order_by(Message.created_at.desc()).limit(20).all()
    
    chats = {}
    for msg in messages:
        other_user_id = msg.recipient_id if msg.sender_id == current_user.id else msg.sender_id
        if other_user_id not in chats:
            user = User.query.get(other_user_id)
            chats[other_user_id] = user.to_dict()
    
    return jsonify(list(chats.values())), 200
