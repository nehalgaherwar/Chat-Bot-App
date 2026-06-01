from flask import Blueprint, render_template, request, jsonify, abort
from flask_login import login_required, current_user
from app import db
from app.models.message import Message
from app.models.group import Group
from app.models.group_member import GroupMember
from sqlalchemy import desc

chat_bp = Blueprint('chat', __name__, url_prefix='/api/chat')

@chat_bp.route('/messages/<int:recipient_id>')
@login_required
def get_direct_messages(recipient_id):
    """Get direct messages between current user and recipient"""
    messages = Message.query.filter(
        db.or_(
            db.and_(Message.sender_id == current_user.id, Message.recipient_id == recipient_id),
            db.and_(Message.sender_id == recipient_id, Message.recipient_id == current_user.id)
        ),
        Message.group_id == None
    ).order_by(Message.created_at.asc()).all()
    
    # Mark messages as read
    Message.query.filter(
        Message.recipient_id == current_user.id,
        Message.sender_id == recipient_id,
        Message.is_read == False
    ).update({'is_read': True})
    db.session.commit()
    
    return jsonify([msg.to_dict() for msg in messages]), 200

@chat_bp.route('/group/<int:group_id>/messages')
@login_required
def get_group_messages(group_id):
    """Get messages from a group"""
    group = Group.query.get_or_404(group_id)
    
    # Check if user is member of group
    if not current_user in group.members:
        abort(403)
    
    messages = Message.query.filter_by(group_id=group_id).order_by(Message.created_at.asc()).all()
    
    return jsonify([msg.to_dict() for msg in messages]), 200

@chat_bp.route('/group', methods=['POST'])
@login_required
def create_group():
    """Create a new group"""
    data = request.get_json()
    name = data.get('name', '').strip()
    description = data.get('description', '').strip()
    member_ids = data.get('member_ids', [])
    
    if not name:
        return jsonify({'success': False, 'message': 'Group name is required'}), 400
    
    # Create group
    group = Group(name=name, description=description, created_by=current_user.id)
    db.session.add(group)
    db.session.flush()
    
    # Add creator as admin member
    admin_member = GroupMember(user_id=current_user.id, group_id=group.id, is_admin=True)
    db.session.add(admin_member)
    
    # Add other members
    for member_id in member_ids:
        if member_id != current_user.id:
            member = GroupMember(user_id=member_id, group_id=group.id, is_admin=False)
            db.session.add(member)
    
    db.session.commit()
    
    return jsonify({'success': True, 'group': group.to_dict()}), 201

@chat_bp.route('/group/<int:group_id>', methods=['POST'])
@login_required
def add_group_members(group_id):
    """Add members to a group"""
    group = Group.query.get_or_404(group_id)
    
    # Check if user is admin
    is_admin = GroupMember.query.filter_by(user_id=current_user.id, group_id=group_id, is_admin=True).first()
    if not is_admin and group.created_by != current_user.id:
        abort(403)
    
    data = request.get_json()
    member_ids = data.get('member_ids', [])
    
    for member_id in member_ids:
        existing = GroupMember.query.filter_by(user_id=member_id, group_id=group_id).first()
        if not existing:
            member = GroupMember(user_id=member_id, group_id=group_id, is_admin=False)
            db.session.add(member)
    
    db.session.commit()
    
    return jsonify({'success': True, 'message': 'Members added'}), 200

@chat_bp.route('/group/<int:group_id>/members')
@login_required
def get_group_members(group_id):
    """Get members of a group"""
    group = Group.query.get_or_404(group_id)
    members = [member.user.to_dict() for member in group.memberships]
    
    return jsonify(members), 200
