from flask import Blueprint, request, jsonify, session
from flask_cors import cross_origin
import requests
import json
from datetime import datetime
from config import Config

# Create blueprint for social posts
social_posts_bp = Blueprint('social_posts', __name__, url_prefix='/api')

class SocialPostManager:
    """Manager class for handling social media posts"""
    
    def __init__(self):
        self.config = Config()
    
    def create_post(self, account_id, content, media_url=None):
        """Create a post on a social media platform"""
        try:
            platform = account_id.split('_')[0]
            user_id = session.get('user_id', 'demo_user')
            
            # Check if user has access to this account
            if not self._verify_account_access(account_id, user_id):
                return {'error': 'Account not found or access denied'}, 403
            
            # Simulate posting to different platforms
            post_result = self._simulate_platform_post(platform, content, media_url)
            
            # Store post record (in production, save to database)
            post_record = {
                'id': f'post_{platform}_{datetime.now().strftime("%Y%m%d_%H%M%S")}',
                'account_id': account_id,
                'platform': platform,
                'content': content,
                'media_url': media_url,
                'status': 'published',
                'created_at': datetime.now().isoformat(),
                'platform_post_id': post_result.get('platform_post_id')
            }
            
            return post_record, 200
            
        except Exception as e:
            return {'error': str(e)}, 500
    
    def _verify_account_access(self, account_id, user_id):
        """Verify user has access to the account"""
        platform = account_id.split('_')[0]
        
        # Check session for platform tokens
        if platform == 'fb':
            return session.get('facebook_token') is not None
        elif platform == 'ig':
            return session.get('instagram_token') is not None
        elif platform == 'tw':
            return session.get('twitter_token') is not None
        
        return False
    
    def _simulate_platform_post(self, platform, content, media_url):
        """Simulate posting to different social media platforms"""
        # In production, this would make actual API calls to each platform
        platform_responses = {
            'fb': {
                'platform_post_id': f'fb_post_{datetime.now().timestamp()}',
                'url': f'https://facebook.com/posts/{datetime.now().timestamp()}',
                'engagement': {'likes': 0, 'comments': 0, 'shares': 0}
            },
            'ig': {
                'platform_post_id': f'ig_post_{datetime.now().timestamp()}',
                'url': f'https://instagram.com/p/{datetime.now().timestamp()}',
                'engagement': {'likes': 0, 'comments': 0}
            },
            'tw': {
                'platform_post_id': f'tw_post_{datetime.now().timestamp()}',
                'url': f'https://twitter.com/status/{datetime.now().timestamp()}',
                'engagement': {'likes': 0, 'retweets': 0, 'replies': 0}
            }
        }
        
        return platform_responses.get(platform, {})
    
    def get_user_posts(self, user_id, limit=20):
        """Get recent posts for a user"""
        # In production, query database for user's posts
        # For demo, return empty list
        return []

# Initialize manager
post_manager = SocialPostManager()

@social_posts_bp.route('/social-accounts/<account_id>/post', methods=['POST'])
@cross_origin()
def create_social_post(account_id):
    """Create a new post on a social media platform"""
    try:
        data = request.get_json()
        
        if not data or not data.get('content'):
            return jsonify({'error': 'Post content is required'}), 400
        
        content = data['content'].strip()
        media_url = data.get('media_url', '').strip() or None
        
        if len(content) > 2000:  # Basic content length validation
            return jsonify({'error': 'Post content is too long (max 2000 characters)'}), 400
        
        post_record, status_code = post_manager.create_post(account_id, content, media_url)
        
        return jsonify(post_record), status_code
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@social_posts_bp.route('/posts', methods=['GET'])
@cross_origin()
def get_user_posts():
    """Get recent posts for the current user"""
    try:
        user_id = session.get('user_id', 'demo_user')
        limit = request.args.get('limit', 20, type=int)
        
        posts = post_manager.get_user_posts(user_id, limit)
        
        return jsonify(posts), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@social_posts_bp.route('/posts/analytics', methods=['GET'])
@cross_origin()
def get_posts_analytics():
    """Get analytics for user's posts"""
    try:
        user_id = session.get('user_id', 'demo_user')
        
        # Mock analytics data
        analytics = {
            'total_posts': 0,
            'total_engagement': 0,
            'platforms': {
                'facebook': {'posts': 0, 'engagement': 0},
                'instagram': {'posts': 0, 'engagement': 0},
                'twitter': {'posts': 0, 'engagement': 0}
            },
            'recent_performance': {
                'last_7_days': {'posts': 0, 'engagement': 0},
                'last_30_days': {'posts': 0, 'engagement': 0}
            }
        }
        
        return jsonify(analytics), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500