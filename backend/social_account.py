from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from src.models.user import db

class SocialAccount(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    platform = db.Column(db.String(50), nullable=False)  # e.g., 'facebook', 'twitter', 'instagram'
    platform_account_id = db.Column(db.String(255), nullable=False)
    display_name = db.Column(db.String(255), nullable=True)
    access_token = db.Column(db.Text, nullable=False)  # Encrypted in production
    refresh_token = db.Column(db.Text, nullable=True)  # Encrypted in production
    expires_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship with User
    user = db.relationship('User', backref=db.backref('social_accounts', lazy=True))
    
    # Unique constraint to prevent duplicate accounts per platform per user
    __table_args__ = (db.UniqueConstraint('user_id', 'platform', 'platform_account_id'),)

    def __repr__(self):
        return f'<SocialAccount {self.platform}:{self.display_name}>'

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'platform': self.platform,
            'platform_account_id': self.platform_account_id,
            'display_name': self.display_name,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'expires_at': self.expires_at.isoformat() if self.expires_at else None
            # Note: We don't include access_token or refresh_token in the dict for security
        }

