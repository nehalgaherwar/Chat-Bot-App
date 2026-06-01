from datetime import datetime
from app import db

class GroupMember(db.Model):
    """Model for managing group membership"""
    __tablename__ = 'group_members'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    group_id = db.Column(db.Integer, db.ForeignKey('groups.id'), nullable=False, index=True)
    joined_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_admin = db.Column(db.Boolean, default=False)
    
    # Relationships
    user = db.relationship('User', backref='group_memberships')
    group = db.relationship('Group', backref='memberships')
    
    __table_args__ = (db.UniqueConstraint('user_id', 'group_id', name='_user_group_uc'),)
    
    def __repr__(self):
        return f'<GroupMember user_id={self.user_id} group_id={self.group_id}>'
