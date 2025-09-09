# Multi-Social Media API Integration System

A comprehensive web application for managing multiple social media accounts, creating posts, and analyzing performance across different platforms.

## Features

### 🔐 Authentication & Authorization
- OAuth 2.0 integration with major social media platforms
- Secure session management
- JWT token-based authentication

### 📱 Supported Platforms
- **Facebook** - Post content, manage pages
- **Twitter/X** - Tweet and engage with followers
- **Instagram** - Share photos and stories
- **LinkedIn** - Professional networking posts
- **TikTok** - Short-form video content

### 🎯 Core Functionality
- **Account Management**: Connect and disconnect social media accounts
- **Content Creation**: Create and publish posts across multiple platforms
- **Analytics Dashboard**: Track engagement, reach, and performance metrics
- **Unified Interface**: Manage all accounts from a single dashboard

## Project Structure

```
├── frontend/                 # React frontend application
│   ├── public/              # Static files
│   ├── src/                 # Source code
│   │   ├── components/      # React components
│   │   │   ├── Dashboard.jsx          # Main dashboard component
│   │   │   ├── ConnectAccountModal.jsx # Account connection modal
│   │   │   ├── PostModal.jsx          # Post creation modal
│   │   │   ├── Analytics.jsx          # Analytics dashboard
│   │   │   └── ui/                    # UI components
│   │   └── main.jsx        # Entry point
│   ├── package.json        # Frontend dependencies
│   └── vite.config.js      # Vite configuration
├── backend/                 # Python Flask backend
│   ├── auth.py             # Authentication logic
│   ├── main.py             # Main application
│   ├── social_account.py   # Social account management
│   ├── social_accounts.py  # Social accounts utilities
│   ├── social_posts.py     # Post creation and management
│   ├── user.py             # User management
│   ├── .env                # Environment variables
│   └── requirements.txt    # Backend dependencies
├── docs/                    # Documentation
│   ├── Research Findings_*  # Research documentation
│   ├── System Design Document_* # System design
│   └── Test Results_*       # Test documentation
└── todo.md                 # Project todo list
```

## Getting Started

### Frontend Setup

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Start the development server:
   ```bash
   npm run dev
   ```

### Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Start the Flask server:
   ```bash
   python main.py
   ```

## Features

- Multi-platform social media integration
- User authentication and authorization
- Social account management
- Post scheduling and management
- Dashboard for monitoring social media activities

## Technologies Used

### Frontend
- React 18
- Vite
- React Router
- Axios

### Backend
- Flask
- SQLAlchemy
- JWT Authentication
- Social Media APIs (Twitter, Facebook, Instagram)

## Documentation

Detailed documentation can be found in the `docs/` directory:
- System Design Document
- Research Findings
- Test Results

## License

MIT License# didactic-lamp
