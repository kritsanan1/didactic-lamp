from flask import Blueprint, jsonify, request, session
from flask_cors import cross_origin
import requests
import os
from urllib.parse import urlencode
from config import Config

social_accounts_bp = Blueprint('social_accounts', __name__)

# For demo purposes, we'll simulate a unified API service
# In production, you would use a real service like Ayrshare, Unipile, etc.
UNIFIED_API_BASE_URL = "https://api.example-unified-service.com"
UNIFIED_API_KEY = os.environ.get('UNIFIED_API_KEY', 'demo_api_key')

@social_accounts_bp.route('/social-accounts', methods=['GET'])
@cross_origin()
def get_social_accounts():
    """Get all connected social media accounts for the authenticated user"""
    try:
        # Get user_id from session (in production, use JWT token)
        user_id = session.get('user_id', 'demo_user')
        
        accounts = []
        
        # Check for connected Facebook account
        if session.get('facebook_token'):
            accounts.append({
                'id': f'fb_{user_id}',
                'platform': 'facebook',
                'username': session.get('facebook_username', 'Facebook User'),
                'connected_at': '2024-01-01T00:00:00Z',
                'status': 'active'
            })
        
        # Check for connected Instagram account
        if session.get('instagram_token'):
            accounts.append({
                'id': f'ig_{user_id}',
                'platform': 'instagram',
                'username': session.get('instagram_username', 'Instagram User'),
                'connected_at': '2024-01-01T00:00:00Z',
                'status': 'active'
            })
        
        # Check for connected Twitter account
        if session.get('twitter_token'):
            accounts.append({
                'id': f'tw_{user_id}',
                'platform': 'twitter',
                'username': session.get('twitter_username', 'Twitter User'),
                'connected_at': '2024-01-01T00:00:00Z',
                'status': 'active'
            })
        
        return jsonify(accounts), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@social_accounts_bp.route('/social-accounts/connect', methods=['POST'])
def connect_social_account():
    """Initiate connection process for a new social media account"""
    user = get_current_user()
    if not user:
        return jsonify({'error': 'Authentication required'}), 401
    
    data = request.json
    if not data or not data.get('platform'):
        return jsonify({'error': 'Platform is required'}), 400
    
    platform = data['platform'].lower()
    
    # Supported platforms (for demo)
    supported_platforms = ['facebook', 'twitter', 'instagram', 'linkedin', 'tiktok']
    if platform not in supported_platforms:
        return jsonify({'error': f'Platform {platform} is not supported'}), 400
    
    # In a real implementation, you would call the unified API to get the authorization URL
    # For demo purposes, we'll simulate this
    auth_url = f"https://oauth.{platform}.com/authorize?" + urlencode({
        'client_id': f'demo_client_id_{platform}',
        'redirect_uri': f'{request.host_url}api/social-accounts/callback',
        'scope': 'read_profile,publish_posts',
        'state': f'{user.id}:{platform}',
        'response_type': 'code'
    })
    
    return jsonify({
        'authorization_url': auth_url,
        'platform': platform
    }), 200

@social_accounts_bp.route('/social-accounts/callback', methods=['POST'])
def handle_oauth_callback():
    """Handle OAuth callback from social media platforms"""
    user = get_current_user()
    if not user:
        return jsonify({'error': 'Authentication required'}), 401
    
    data = request.json
    if not data or not data.get('code') or not data.get('state'):
        return jsonify({'error': 'Authorization code and state are required'}), 400
    
    code = data['code']
    state = data['state']
    
    # Parse state to get user_id and platform
    try:
        state_user_id, platform = state.split(':')
        if int(state_user_id) != user.id:
            return jsonify({'error': 'Invalid state parameter'}), 400
    except (ValueError, IndexError):
        return jsonify({'error': 'Invalid state parameter'}), 400
    
    # In a real implementation, you would exchange the code for tokens via the unified API
    # For demo purposes, we'll simulate this
    try:
        # Simulate token exchange
        demo_tokens = {
            'access_token': f'demo_access_token_{platform}_{user.id}',
            'refresh_token': f'demo_refresh_token_{platform}_{user.id}',
            'platform_account_id': f'demo_account_id_{platform}_{user.id}',
            'display_name': f'Demo {platform.title()} Account'
        }
        
        # Check if account already exists
        existing_account = SocialAccount.query.filter_by(
            user_id=user.id,
            platform=platform,
            platform_account_id=demo_tokens['platform_account_id']
        ).first()
        
        if existing_account:
            # Update existing account
            existing_account.access_token = demo_tokens['access_token']
            existing_account.refresh_token = demo_tokens['refresh_token']
            existing_account.display_name = demo_tokens['display_name']
            db.session.commit()
            account = existing_account
        else:
            # Create new account
            account = SocialAccount(
                user_id=user.id,
                platform=platform,
                platform_account_id=demo_tokens['platform_account_id'],
                display_name=demo_tokens['display_name'],
                access_token=demo_tokens['access_token'],
                refresh_token=demo_tokens['refresh_token']
            )
            db.session.add(account)
            db.session.commit()
        
        return jsonify({
            'message': f'{platform.title()} account connected successfully',
            'account': account.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to connect account'}), 500

@social_accounts_bp.route('/social-accounts/<account_id>', methods=['DELETE'])
@cross_origin()
def disconnect_social_account(account_id):
    """Disconnect a social media account"""
    try:
        user_id = session.get('user_id', 'demo_user')
        platform = account_id.split('_')[0]
        
        # Remove tokens from session based on platform
        if platform == 'fb':
            session.pop('facebook_token', None)
            session.pop('facebook_username', None)
        elif platform == 'ig':
            session.pop('instagram_token', None)
            session.pop('instagram_username', None)
        elif platform == 'tw':
            session.pop('twitter_token', None)
            session.pop('twitter_username', None)
        else:
            return jsonify({'error': 'Invalid account ID'}), 400
        
        return jsonify({'message': 'Account disconnected successfully'}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@social_accounts_bp.route('/social-accounts/<int:account_id>/post', methods=['POST'])
def post_to_social_account(account_id):
    """Post content to a specific social media account"""
    user = get_current_user()
    if not user:
        return jsonify({'error': 'Authentication required'}), 401
    
    account = SocialAccount.query.filter_by(id=account_id, user_id=user.id).first()
    if not account:
        return jsonify({'error': 'Account not found'}), 404
    
    data = request.json
    if not data or not data.get('content'):
        return jsonify({'error': 'Content is required'}), 400
    
    content = data['content']
    media_url = data.get('media_url')
    
    try:
        # In a real implementation, you would call the unified API to post content
        # For demo purposes, we'll simulate this
        post_data = {
            'platform': account.platform,
            'account_id': account.platform_account_id,
            'content': content,
            'media_url': media_url,
            'access_token': account.access_token
        }
        
        # Simulate successful post
        demo_post_id = f'demo_post_{account.platform}_{account_id}_{len(content)}'
        
        return jsonify({
            'message': 'Post published successfully',
            'post_id': demo_post_id,
            'platform': account.platform,
            'content': content
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to publish post'}), 500

@social_accounts_bp.route('/social-accounts/<int:account_id>/profile', methods=['GET'])
def get_social_account_profile(account_id):
    """Get profile data for a specific social media account"""
    user = get_current_user()
    if not user:
        return jsonify({'error': 'Authentication required'}), 401
    
    account = SocialAccount.query.filter_by(id=account_id, user_id=user.id).first()
    if not account:
        return jsonify({'error': 'Account not found'}), 404
    
    try:
        # In a real implementation, you would call the unified API to get profile data
        # For demo purposes, we'll simulate this
        demo_profile = {
            'platform': account.platform,
            'account_id': account.platform_account_id,
            'display_name': account.display_name,
            'followers_count': 1234,
            'following_count': 567,
            'posts_count': 89,
            'profile_picture_url': f'https://demo-avatar.com/{account.platform}/{account.platform_account_id}',
            'bio': f'Demo bio for {account.display_name} on {account.platform.title()}'
        }
        
        return jsonify(demo_profile), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get profile data'}), 500

