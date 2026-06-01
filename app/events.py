from flask import request
from flask_socketio import emit

def register_events(socketio):
    """Register all SocketIO events"""
    
    @socketio.on('connect')
    def handle_connect():
        """Handle user connection"""
        from flask_login import current_user
        from app import db
        
        if current_user.is_authenticated:
            current_user.status = 'online'
            db.session.commit()
            emit('user_online', {
                'user_id': current_user.id,
                'username': current_user.username,
                'status': 'online'
            }, broadcast=True)

    @socketio.on('disconnect')
    def handle_disconnect():
        """Handle user disconnection"""
        from flask_login import current_user
        from app import db
        
        if current_user.is_authenticated:
            current_user.status = 'offline'
            db.session.commit()
            emit('user_offline', {'user_id': current_user.id}, broadcast=True)

    @socketio.on('send_message')
    def handle_send_message(data):
        """Handle incoming direct message"""
        from flask_login import current_user
        from app import db
        from app.models.message import Message
        
        if not current_user.is_authenticated:
            return False
        
        content = data.get('content', '').strip()
        recipient_id = data.get('recipient_id')
        
        if not content or not recipient_id:
            return False
        
        # Create message
        message = Message(
            content=content,
            sender_id=current_user.id,
            recipient_id=recipient_id,
            is_read=False
        )
        db.session.add(message)
        db.session.commit()
        
        # Emit message to both users
        message_data = message.to_dict()
        emit('receive_message', message_data, to=f'user_{recipient_id}')
        emit('message_sent', message_data)
        
        return True

    @socketio.on('send_group_message')
    def handle_send_group_message(data):
        """Handle incoming group message"""
        from flask_login import current_user
        from app import db
        from app.models.message import Message
        from app.models.group import Group
        
        if not current_user.is_authenticated:
            return False
        
        content = data.get('content', '').strip()
        group_id = data.get('group_id')
        
        if not content or not group_id:
            return False
        
        # Check if user is member of group
        group = Group.query.get(group_id)
        if not group or current_user not in group.members:
            return False
        
        # Create message
        message = Message(
            content=content,
            sender_id=current_user.id,
            group_id=group_id
        )
        db.session.add(message)
        db.session.commit()
        
        # Emit message to group
        message_data = message.to_dict()
        emit('receive_group_message', message_data, to=f'group_{group_id}')
        
        return True

    @socketio.on('join_direct_chat')
    def handle_join_direct_chat(data):
        """User joins a direct chat room"""
        from flask_login import current_user
        from flask_socketio import join_room
        
        if not current_user.is_authenticated:
            return False
        
        recipient_id = data.get('recipient_id')
        room = f'user_{current_user.id}_dm_{recipient_id}'
        join_room(room)
        emit('user_joined', {'username': current_user.username})

    @socketio.on('join_group_chat')
    def handle_join_group_chat(data):
        """User joins a group chat room"""
        from flask_login import current_user
        from flask_socketio import join_room
        
        if not current_user.is_authenticated:
            return False
        
        group_id = data.get('group_id')
        room = f'group_{group_id}'
        join_room(room)
        emit('user_joined_group', {
            'username': current_user.username,
            'user_id': current_user.id
        }, to=room)

    @socketio.on('leave_direct_chat')
    def handle_leave_direct_chat(data):
        """User leaves a direct chat room"""
        from flask_login import current_user
        from flask_socketio import leave_room
        
        if not current_user.is_authenticated:
            return False
        
        recipient_id = data.get('recipient_id')
        room = f'user_{current_user.id}_dm_{recipient_id}'
        leave_room(room)

    @socketio.on('leave_group_chat')
    def handle_leave_group_chat(data):
        """User leaves a group chat room"""
        from flask_login import current_user
        from flask_socketio import leave_room
        
        if not current_user.is_authenticated:
            return False
        
        group_id = data.get('group_id')
        room = f'group_{group_id}'
        leave_room(room)

    @socketio.on('typing')
    def handle_typing(data):
        """Handle typing indicator"""
        from flask_login import current_user
        
        if not current_user.is_authenticated:
            return False
        
        recipient_id = data.get('recipient_id')
        if recipient_id:
            room = f'user_{recipient_id}_dm_{current_user.id}'
            emit('user_typing', {
                'username': current_user.username,
                'user_id': current_user.id
            }, to=room)

    @socketio.on('typing_group')
    def handle_typing_group(data):
        """Handle typing indicator in group"""
        from flask_login import current_user
        
        if not current_user.is_authenticated:
            return False
        
        group_id = data.get('group_id')
        if group_id:
            room = f'group_{group_id}'
            emit('user_typing_group', {
                'username': current_user.username,
                'user_id': current_user.id
            }, to=room)
from flask_socketio import emit, join_room, leave_room, rooms
from flask_login import current_user
from app import db, socketio
from app.models.message import Message
from app.models.group import Group
from datetime import datetime

# Track connected users
connected_users = {}

@socketio.on('connect')
def handle_connect():
    """Handle user connection"""
    if current_user.is_authenticated:
        connected_users[current_user.id] = {'username': current_user.username, 'sid': request.sid}
        current_user.status = 'online'
        db.session.commit()
        
        # Broadcast user online status
        emit('user_online', {'user_id': current_user.id, 'username': current_user.username}, broadcast=True)

@socketio.on('disconnect')
def handle_disconnect():
    """Handle user disconnection"""
    if current_user.is_authenticated:
        if current_user.id in connected_users:
            del connected_users[current_user.id]
        
        current_user.status = 'offline'
        db.session.commit()
        
        # Broadcast user offline status
        emit('user_offline', {'user_id': current_user.id}, broadcast=True)

@socketio.on('send_message')
def handle_send_message(data):
    """Handle incoming direct message"""
    if not current_user.is_authenticated:
        return False
    
    content = data.get('content', '').strip()
    recipient_id = data.get('recipient_id')
    
    if not content or not recipient_id:
        return False
    
    # Create message
    message = Message(
        content=content,
        sender_id=current_user.id,
        recipient_id=recipient_id,
        is_read=False
    )
    db.session.add(message)
    db.session.commit()
    
    # Emit message to both users
    message_data = message.to_dict()
    emit('receive_message', message_data, to=f'user_{recipient_id}')
    emit('message_sent', message_data)
    
    return True

@socketio.on('send_group_message')
def handle_send_group_message(data):
    """Handle incoming group message"""
    if not current_user.is_authenticated:
        return False
    
    content = data.get('content', '').strip()
    group_id = data.get('group_id')
    
    if not content or not group_id:
        return False
    
    # Check if user is member of group
    group = Group.query.get(group_id)
    if not group or current_user not in group.members:
        return False
    
    # Create message
    message = Message(
        content=content,
        sender_id=current_user.id,
        group_id=group_id
    )
    db.session.add(message)
    db.session.commit()
    
    # Emit message to group
    message_data = message.to_dict()
    emit('receive_group_message', message_data, to=f'group_{group_id}')
    
    return True

@socketio.on('join_direct_chat')
def handle_join_direct_chat(data):
    """User joins a direct chat room"""
    if not current_user.is_authenticated:
        return False
    
    recipient_id = data.get('recipient_id')
    # Create a room name based on user IDs
    room = f'user_{min(current_user.id, recipient_id)}_to_{max(current_user.id, recipient_id)}'
    join_room(room)
    emit('user_joined', {'username': current_user.username})

@socketio.on('join_group_chat')
def handle_join_group_chat(data):
    """User joins a group chat room"""
    if not current_user.is_authenticated:
        return False
    
    group_id = data.get('group_id')
    room = f'group_{group_id}'
    join_room(room)
    emit('user_joined_group', {'username': current_user.username, 'user_id': current_user.id})

@socketio.on('leave_direct_chat')
def handle_leave_direct_chat(data):
    """User leaves a direct chat room"""
    if not current_user.is_authenticated:
        return False
    
    recipient_id = data.get('recipient_id')
    room = f'user_{min(current_user.id, recipient_id)}_to_{max(current_user.id, recipient_id)}'
    leave_room(room)
    emit('user_left', {'username': current_user.username})

@socketio.on('leave_group_chat')
def handle_leave_group_chat(data):
    """User leaves a group chat room"""
    if not current_user.is_authenticated:
        return False
    
    group_id = data.get('group_id')
    room = f'group_{group_id}'
    leave_room(room)
    emit('user_left_group', {'username': current_user.username, 'user_id': current_user.id})

@socketio.on('typing')
def handle_typing(data):
    """Handle typing indicator"""
    if not current_user.is_authenticated:
        return False
    
    recipient_id = data.get('recipient_id')
    if recipient_id:
        emit('user_typing', {'username': current_user.username, 'user_id': current_user.id}, to=f'user_{recipient_id}')

@socketio.on('typing_group')
def handle_typing_group(data):
    """Handle typing indicator in group"""
    if not current_user.is_authenticated:
        return False
    
    group_id = data.get('group_id')
    if group_id:
        emit('user_typing_group', {'username': current_user.username, 'user_id': current_user.id}, to=f'group_{group_id}')
