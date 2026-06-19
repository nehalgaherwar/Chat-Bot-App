# ChartBot - Real-Time Chat Application

A Python-based real-time chat application built with Flask, Flask-SocketIO, and SQLAlchemy. Features instant messaging, user profiles, and group chat capabilities.

## Features

✨ **Core Features:**
- 🔐 User authentication and registration
- 👤 User profiles with bio and profile pictures
- 💬 Instant direct messaging
- 👥 Group chat with multiple members
- 🟢 Real-time online status
- ⌨️ Typing indicators
- 📱 Responsive design

## Project Structure

```
chartbot/
├── app/
│   ├── __init__.py                 # Application factory
│   ├── events.py                   # WebSocket events
│   ├── models/
│   │   ├── __init__.py
│   │   ├── user.py                 # User model
│   │   ├── message.py              # Message model
│   │   ├── group.py                # Group model
│   │   └── group_member.py         # Group membership model
│   ├── routes/
│   │   ├── auth.py                 # Authentication routes
│   │   ├── main.py                 # Main routes
│   │   └── chat.py                 # Chat API routes
│   ├── static/
│   │   ├── css/
│   │   │   └── style.css           # Main stylesheet
│   │   └── js/
│   │       ├── main.js             # Main JavaScript
│   │       └── dashboard.js        # Dashboard functionality
│   └── templates/
│       ├── base.html               # Base template
│       ├── index.html              # Home page
│       ├── login.html              # Login page
│       ├── register.html           # Registration page
│       ├── dashboard.html          # Main dashboard
│       └── profile.html            # User profile
├── config.py                        # Configuration
├── run.py                           # Application entry point
├── requirements.txt                 # Python dependencies
└── README.md                        # This file
```


##screenshot:-
             <img width="1852" height="916" alt="Screenshot 2026-05-31 223056" src="https://github.com/user-attachments/assets/29331584-7d35-43bc-8b02-669edb5753bc" />
             

## Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Setups

1. **Clone or navigate to the project directory:**
   ```bash
   cd chartbot
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment:**
   - On Windows:
     ```bash
     venv\Scripts\activate
     ```
   - On macOS/Linux:
     ```bash
     source venv/bin/activate
     ```

4. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Running the Application

1. **Start the development server:**
   ```bash
   python run.py
   ```

2. **Open your browser and navigate to:**
   ```
   http://localhost:5000
   ```

3. **Create an account or login:**
   - Register a new user account
   - Login with your credentials
   - Start chatting!

### Key Features Usage

#### Direct Messaging
- Click on a user in the sidebar or online users list
- Type your message and press Send
- Messages appear in real-time

#### Group Chat
- Click "Create Group" button
- Enter group name and description
- Select members to add
- Start group conversation

#### User Profile
- Click on your username in the navigation
- Update your bio
- Change password
- View account information

#### Status Indicator
- Your status displays in the navbar
- Status automatically updates to "online" when connected
- Changes to "offline" when disconnected

## Database Models

### User
- Username (unique)
- Email (unique)
- Password (hashed)
- Profile picture URL
- Bio
- Status (online/offline/away)
- Timestamps

### Message
- Content
- Sender (User FK)
- Recipient (User FK) - for direct messages
- Group (Group FK) - for group messages
- Read status
- Timestamps

### Group
- Name
- Description
- Profile picture
- Creator (User FK)
- Members (Many-to-Many)
- Timestamps

### GroupMember
- User (FK)
- Group (FK)
- Is admin flag
- Join timestamp

## API Endpoints

### Authentication
- `POST /auth/register` - Register new user
- `POST /auth/login` - User login
- `GET /auth/logout` - User logout
- `GET /auth/profile` - Get user profile
- `POST /auth/profile` - Update user profile
- `GET /auth/profile/status/<status>` - Update user status

### Main
- `GET /` - Home page
- `GET /dashboard` - Main dashboard
- `GET /api/users` - Get all users
- `GET /api/groups` - Get user's groups
- `GET /api/recent-chats` - Get recent conversations

### Chat
- `GET /api/chat/messages/<recipient_id>` - Get direct messages
- `GET /api/chat/group/<group_id>/messages` - Get group messages
- `POST /api/chat/group` - Create new group
- `POST /api/chat/group/<group_id>` - Add members to group
- `GET /api/chat/group/<group_id>/members` - Get group members

## WebSocket Events

### Client → Server
- `send_message` - Send direct message
- `send_group_message` - Send group message
- `join_direct_chat` - Join direct chat room
- `join_group_chat` - Join group chat room
- `leave_direct_chat` - Leave direct chat
- `leave_group_chat` - Leave group chat
- `typing` - Send typing indicator (direct)
- `typing_group` - Send typing indicator (group)

### Server → Client
- `receive_message` - Receive direct message
- `receive_group_message` - Receive group message
- `user_online` - User came online
- `user_offline` - User went offline
- `user_joined` - User joined chat
- `user_joined_group` - User joined group
- `user_left` - User left chat
- `user_left_group` - User left group
- `user_typing` - User is typing
- `user_typing_group` - User typing in group

## Technologies Used

### Backend
- **Flask** - Web framework
- **Flask-SocketIO** - Real-time WebSocket communication
- **SQLAlchemy** - ORM
- **Flask-Login** - User session management
- **Werkzeug** - Password hashing

### Frontend
- **HTML5** - Markup
- **CSS3** - Styling
- **JavaScript** - Client-side logic
- **Socket.IO** - Real-time communication

### Database
- **SQLite** - Default (can be upgraded to PostgreSQL)

## Configuration

Edit `config.py` to customize:

```python
# Database
SQLALCHEMY_DATABASE_URI = 'sqlite:///chatbot.db'

# Session
PERMANENT_SESSION_LIFETIME = timedelta(days=7)

# Secret key (change in production)
SECRET_KEY = 'your-secret-key-here'
```

## Security Notes

⚠️ **Important for Production:**

1. Change `SECRET_KEY` in `config.py` to a secure random value
2. Set `DEBUG = False` in production
3. Set `SESSION_COOKIE_SECURE = True` when using HTTPS
4. Use environment variables for sensitive configuration
5. Enable HTTPS/SSL
6. Implement rate limiting
7. Add CSRF protection for forms
8. Use strong password hashing (already implemented)

## Troubleshooting

### WebSocket Connection Issues
- Ensure SocketIO is running properly
- Check browser console for errors
- Verify firewall allows WebSocket connections

### Database Issues
- Delete `chatbot.db` to reset the database
- Ensure the `instance` folder has write permissions

### Messages Not Sending
- Check that both users are in the same room
- Verify Socket.IO connection is established
- Check browser console and server logs

## Future Enhancements

- Message encryption
- File/image sharing
- Message search
- User blocking
- Message reactions/emojis
- Voice/video calls
- Message editing/deletion
- Read receipts
- Push notifications
- Dark mode
- Message pagination
- User roles and permissions

## Contributing

Feel free to fork this project and submit pull requests for any improvements.

## License

This project is open source and available under the MIT License.

## Support

For issues and questions, please create an issue on the repository.

---

**Built with ❤️ using Flask and Socket.IO by Nehal_Gaherwar**
