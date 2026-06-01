from datetime import datetime
from app import db

class Group(db.Model):
    """Group model for group chats"""
    __tablename__ = 'groups'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False, index=True)
    description = db.Column(db.Text, default='')
    group_picture = db.Column(db.String(255), default='default_group.png')
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    creator = db.relationship('User', backref='created_groups')
    
    def to_dict(self):
        """Convert group to dictionary"""
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'group_picture': self.group_picture,
            'created_by': self.created_by,
            'creator_username': self.creator.username if self.creator else None,
            'member_count': len(self.members) if self.members else 0,
            'created_at': self.created_at.isoformat()
        }
    
    def __repr__(self):
        return f'<Group {self.name}>'
