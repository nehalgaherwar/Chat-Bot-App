// Initialize Socket.IO
const socket = io();

// User status handling
socket.on('connect', function() {
    console.log('Connected to server');
});

socket.on('user_online', function(data) {
    console.log('User online:', data.username);
    updateUserStatus(data.user_id, 'online');
});

socket.on('user_offline', function(data) {
    console.log('User offline:', data.user_id);
    updateUserStatus(data.user_id, 'offline');
});

// Update user status indicator
function updateUserStatus(userId, status) {
    const userElement = document.querySelector(`[data-user-id="${userId}"]`);
    if (userElement) {
        const statusIndicator = userElement.querySelector('.status-indicator');
        if (statusIndicator) {
            statusIndicator.className = `status-indicator ${status}`;
        }
    }
}

// Typing indicator
let typingTimeout;
function handleTyping(inputElement, recipientId, eventName = 'typing') {
    clearTimeout(typingTimeout);
    socket.emit(eventName, { recipient_id: recipientId });
    
    typingTimeout = setTimeout(() => {
        // Typing stopped
    }, 2000);
}

socket.on('user_typing', function(data) {
    console.log('User typing:', data.username);
    showTypingIndicator(data.username);
});

function showTypingIndicator(username) {
    const typingDiv = document.createElement('div');
    typingDiv.className = 'typing-indicator';
    typingDiv.textContent = `${username} is typing...`;
    
    const messagesContainer = document.getElementById('messagesContainer');
    if (messagesContainer) {
        messagesContainer.appendChild(typingDiv);
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
        
        setTimeout(() => {
            typingDiv.remove();
        }, 2000);
    }
}
