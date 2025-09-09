from flask import Blueprint, request, jsonify, redirect, url_for, session
import requests
import urllib.parse
from config import Config
from datetime import datetime, timedelta
import secrets

# Create blueprint for social authentication
social_auth_bp = Blueprint('social_auth', __name__, url_prefix='/auth')

class SocialAuthManager:
    """Manager class for handling social media authentication"""
    
    @staticmethod
    def generate_state():
        """Generate a random state parameter for OAuth security"""
        return secrets.token_urlsafe(32)
    
    @staticmethod
    def validate_state(received_state):
        """Validate the state parameter to prevent CSRF attacks"""
        stored_state = session.get('oauth_state')
        return stored_state and stored_state == received_state

class FacebookAuth:
    """Handle Facebook OAuth authentication"""
    
    @staticmethod
    def get_auth_url():
        """Generate Facebook OAuth authorization URL"""
        if not Config.FACEBOOK_APP_ID:
            return None
            
        state = SocialAuthManager.generate_state()
        session['oauth_state'] = state
        
        params = {
            'client_id': Config.FACEBOOK_APP_ID,
            'redirect_uri': Config.FACEBOOK_REDIRECT_URI,
            'scope': 'email,public_profile,pages_show_list,pages_read_engagement',
            'response_type': 'code',
            'state': state
        }
        
        base_url = 'https://www.facebook.com/v18.0/dialog/oauth'
        return f"{base_url}?{urllib.parse.urlencode(params)}"
    
    @staticmethod
    def exchange_code_for_token(code, state):
        """Exchange authorization code for access token"""
        if not SocialAuthManager.validate_state(state):
            return {'error': 'Invalid state parameter'}
            
        token_url = 'https://graph.facebook.com/v18.0/oauth/access_token'
        params = {
            'client_id': Config.FACEBOOK_APP_ID,
            'client_secret': Config.FACEBOOK_APP_SECRET,
            'redirect_uri': Config.FACEBOOK_REDIRECT_URI,
            'code': code
        }
        
        try:
            response = requests.post(token_url, params=params)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            return {'error': f'Token exchange failed: {str(e)}'}

class InstagramAuth:
    """Handle Instagram Basic Display API authentication"""
    
    @staticmethod
    def get_auth_url():
        """Generate Instagram OAuth authorization URL"""
        if not Config.INSTAGRAM_APP_ID:
            return None
            
        state = SocialAuthManager.generate_state()
        session['oauth_state'] = state
        
        params = {
            'client_id': Config.INSTAGRAM_APP_ID,
            'redirect_uri': Config.INSTAGRAM_REDIRECT_URI,
            'scope': 'user_profile,user_media',
            'response_type': 'code',
            'state': state
        }
        
        base_url = 'https://api.instagram.com/oauth/authorize'
        return f"{base_url}?{urllib.parse.urlencode(params)}"
    
    @staticmethod
    def exchange_code_for_token(code, state):
        """Exchange authorization code for access token"""
        if not SocialAuthManager.validate_state(state):
            return {'error': 'Invalid state parameter'}
            
        token_url = 'https://api.instagram.com/oauth/access_token'
        data = {
            'client_id': Config.INSTAGRAM_APP_ID,
            'client_secret': Config.INSTAGRAM_APP_SECRET,
            'grant_type': 'authorization_code',
            'redirect_uri': Config.INSTAGRAM_REDIRECT_URI,
            'code': code
        }
        
        try:
            response = requests.post(token_url, data=data)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            return {'error': f'Token exchange failed: {str(e)}'}

class TwitterAuth:
    """Handle Twitter OAuth 2.0 authentication"""
    
    @staticmethod
    def get_auth_url():
        """Generate Twitter OAuth authorization URL"""
        if not Config.TWITTER_CLIENT_ID:
            return None
            
        state = SocialAuthManager.generate_state()
        session['oauth_state'] = state
        
        params = {
            'response_type': 'code',
            'client_id': Config.TWITTER_CLIENT_ID,
            'redirect_uri': Config.TWITTER_REDIRECT_URI,
            'scope': 'tweet.read tweet.write users.read offline.access',
            'state': state,
            'code_challenge': 'challenge',
            'code_challenge_method': 'plain'
        }
        
        base_url = 'https://twitter.com/i/oauth2/authorize'
        return f"{base_url}?{urllib.parse.urlencode(params)}"
    
    @staticmethod
    def exchange_code_for_token(code, state):
        """Exchange authorization code for access token"""
        if not SocialAuthManager.validate_state(state):
            return {'error': 'Invalid state parameter'}
            
        token_url = 'https://api.twitter.com/2/oauth2/token'
        data = {
            'code': code,
            'grant_type': 'authorization_code',
            'client_id': Config.TWITTER_CLIENT_ID,
            'redirect_uri': Config.TWITTER_REDIRECT_URI,
            'code_verifier': 'challenge'
        }
        
        try:
            response = requests.post(token_url, data=data, auth=(Config.TWITTER_CLIENT_ID, Config.TWITTER_CLIENT_SECRET))
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            return {'error': f'Token exchange failed: {str(e)}'}

# Routes for social authentication
@social_auth_bp.route('/facebook')
def facebook_auth():
    """Initiate Facebook OAuth flow"""
    auth_url = FacebookAuth.get_auth_url()
    if not auth_url:
        return jsonify({'error': 'Facebook API not configured'}), 400
    return redirect(auth_url)

@social_auth_bp.route('/facebook/callback')
def facebook_callback():
    """Handle Facebook OAuth callback"""
    code = request.args.get('code')
    state = request.args.get('state')
    error = request.args.get('error')
    
    if error:
        return jsonify({'error': f'Facebook auth error: {error}'}), 400
    
    if not code:
        return jsonify({'error': 'No authorization code received'}), 400
    
    token_data = FacebookAuth.exchange_code_for_token(code, state)
    if 'error' in token_data:
        return jsonify(token_data), 400
    
    # Store token data in session or database
    session['facebook_token'] = token_data
    return jsonify({'message': 'Facebook authentication successful', 'data': token_data})

@social_auth_bp.route('/instagram')
def instagram_auth():
    """Initiate Instagram OAuth flow"""
    auth_url = InstagramAuth.get_auth_url()
    if not auth_url:
        return jsonify({'error': 'Instagram API not configured'}), 400
    return redirect(auth_url)

@social_auth_bp.route('/instagram/callback')
def instagram_callback():
    """Handle Instagram OAuth callback"""
    code = request.args.get('code')
    state = request.args.get('state')
    error = request.args.get('error')
    
    if error:
        return jsonify({'error': f'Instagram auth error: {error}'}), 400
    
    if not code:
        return jsonify({'error': 'No authorization code received'}), 400
    
    token_data = InstagramAuth.exchange_code_for_token(code, state)
    if 'error' in token_data:
        return jsonify(token_data), 400
    
    # Store token data in session or database
    session['instagram_token'] = token_data
    return jsonify({'message': 'Instagram authentication successful', 'data': token_data})

@social_auth_bp.route('/twitter')
def twitter_auth():
    """Initiate Twitter OAuth flow"""
    auth_url = TwitterAuth.get_auth_url()
    if not auth_url:
        return jsonify({'error': 'Twitter API not configured'}), 400
    return redirect(auth_url)

@social_auth_bp.route('/twitter/callback')
def twitter_callback():
    """Handle Twitter OAuth callback"""
    code = request.args.get('code')
    state = request.args.get('state')
    error = request.args.get('error')
    
    if error:
        return jsonify({'error': f'Twitter auth error: {error}'}), 400
    
    if not code:
        return jsonify({'error': 'No authorization code received'}), 400
    
    token_data = TwitterAuth.exchange_code_for_token(code, state)
    if 'error' in token_data:
        return jsonify(token_data), 400
    
    # Store token data in session or database
    session['twitter_token'] = token_data
    return jsonify({'message': 'Twitter authentication successful', 'data': token_data})

@social_auth_bp.route('/status')
def auth_status():
    """Check authentication status for all platforms"""
    status = {
        'facebook': 'facebook_token' in session,
        'instagram': 'instagram_token' in session,
        'twitter': 'twitter_token' in session
    }
    return jsonify(status)