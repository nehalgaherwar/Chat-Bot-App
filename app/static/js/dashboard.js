// Current chat state
let currentChatType = null;  // 'direct' or 'group'
let currentChatId = null;    // user_id or group_id
let currentUserId = null;

// Get current user ID from the page (you can set this in a data attribute)
document.addEventListener('DOMContentLoaded', async function() {
    loadRecentChats();
    loadGroups();
    loadOnlineUsers();
});

// Load recent direct message conversations
async function loadRecentChats() {
    try {
        const response = await fetch('/api/recent-chats');
        const users = await response.json();
        
        const chatList = document.getElementById('chatList');
        chatList.innerHTML = '';
        
        users.forEach(user => {
            const li = document.createElement('li');
            li.innerHTML = `
                <img src="https://ui-avatars.com/api/?name=${user.username}" alt="${user.username}" class="user-avatar" style="width: 32px; height: 32px; border-radius: 50%;">
                <span>${user.username}</span>
            `;
            li.addEventListener('click', () => selectChat('direct', user.id, user.username));
            chatList.appendChild(li);
        });
    } catch (error) {
        console.error('Error loading recent chats:', error);
    }
}

// Load user groups
async function loadGroups() {
    try {
        const response = await fetch('/api/groups');
        const groups = await response.json();
        
        const groupList = document.getElementById('groupList');
        groupList.innerHTML = '';
        
        groups.forEach(group => {
            const li = document.createElement('li');
            li.innerHTML = `
                <span>👥</span>
                <span>${group.name}</span>
            `;
            li.addEventListener('click', () => selectChat('group', group.id, group.name));
            groupList.appendChild(li);
        });
    } catch (error) {
        console.error('Error loading groups:', error);
    }
}

// Load online users
async function loadOnlineUsers() {
    try {
        const response = await fetch('/api/users');
        const users = await response.json();
        
        const usersList = document.getElementById('usersList');
        usersList.innerHTML = '';
        
        users.forEach(user => {
            const li = document.createElement('li');
            li.setAttribute('data-user-id', user.id);
            li.innerHTML = `
                <span class="status-indicator ${user.status}"></span>
                <span>${user.username}</span>
            `;
            li.addEventListener('click', () => selectChat('direct', user.id, user.username));
            usersList.appendChild(li);
        });
    } catch (error) {
        console.error('Error loading online users:', error);
    }
}

// Select a chat
function selectChat(type, id, name) {
    currentChatType = type;
    currentChatId = id;
    
    document.getElementById('welcomeSection').style.display = 'none';
    document.getElementById('chatWindow').style.display = 'flex';
    document.getElementById('chatTitle').textContent = name;
    
    // Remove active class from all items
    document.querySelectorAll('.chat-list li, .group-list li').forEach(li => {
        li.classList.remove('active');
    });
    
    // Add active class to current item
    event.target.closest('li').classList.add('active');
    
    loadMessages();
    
    // Join chat room
    if (type === 'direct') {
        socket.emit('join_direct_chat', { recipient_id: id });
    } else {
        socket.emit('join_group_chat', { group_id: id });
    }
}

// Load messages for current chat
async function loadMessages() {
    if (!currentChatId) return;
    
    try {
        let url;
        if (currentChatType === 'direct') {
            url = `/api/chat/messages/${currentChatId}`;
        } else {
            url = `/api/chat/group/${currentChatId}/messages`;
        }
        
        const response = await fetch(url);
        const messages = await response.json();
        
        displayMessages(messages);
    } catch (error) {
        console.error('Error loading messages:', error);
    }
}

// Display messages
function displayMessages(messages) {
    const container = document.getElementById('messagesContainer');
    container.innerHTML = '';
    
    messages.forEach(msg => {
        displayMessage(msg);
    });
    
    container.scrollTop = container.scrollHeight;
}

// Display a single message
function displayMessage(msg) {
    const container = document.getElementById('messagesContainer');
    const isSent = msg.sender_id === currentUserId;
    
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${isSent ? 'sent' : 'received'}`;
    
    const time = new Date(msg.created_at).toLocaleTimeString([], { 
        hour: '2-digit', 
        minute: '2-digit' 
    });
    
    messageDiv.innerHTML = `
        ${!isSent ? `<img src="https://ui-avatars.com/api/?name=${msg.sender_username}" alt="${msg.sender_username}" class="message-avatar">` : ''}
        <div class="message-content">
            ${!isSent ? `<div class="message-sender">${msg.sender_username}</div>` : ''}
            <div class="message-bubble">${escapeHtml(msg.content)}</div>
            <div class="message-time">${time}</div>
        </div>
    `;
    
    container.appendChild(messageDiv);
    container.scrollTop = container.scrollHeight;
}

// Handle message submission
document.getElementById('messageForm').addEventListener('submit', async function(e) {
    e.preventDefault();
    
    const input = document.getElementById('messageInput');
    const content = input.value.trim();
    
    if (!content || !currentChatId) return;
    
    try {
        if (currentChatType === 'direct') {
            socket.emit('send_message', {
                content: content,
                recipient_id: currentChatId
            });
        } else {
            socket.emit('send_group_message', {
                content: content,
                group_id: currentChatId
            });
        }
        
        input.value = '';
        input.focus();
    } catch (error) {
        console.error('Error sending message:', error);
    }
});

// Receive message from socket
socket.on('receive_message', function(msg) {
    if (currentChatType === 'direct' && msg.sender_id === currentChatId) {
        displayMessage(msg);
    }
});

socket.on('message_sent', function(msg) {
    if (currentChatType === 'direct' && msg.recipient_id === currentChatId) {
        displayMessage(msg);
    }
});

socket.on('receive_group_message', function(msg) {
    if (currentChatType === 'group' && msg.group_id === currentChatId) {
        displayMessage(msg);
    }
});

// Start DM button
document.getElementById('startDMBtn').addEventListener('click', function() {
    const modal = document.getElementById('userSelectionModal');
    modal.style.display = 'flex';
    
    loadUserSelection();
});

// Create group button
document.getElementById('createGroupBtn').addEventListener('click', function() {
    const modal = document.getElementById('createGroupModal');
    modal.style.display = 'flex';
    
    loadMemberSelection();
});

// Close modals
document.querySelectorAll('.close').forEach(closeBtn => {
    closeBtn.addEventListener('click', function() {
        this.closest('.modal').style.display = 'none';
    });
});

// Load user selection for DM
async function loadUserSelection() {
    try {
        const response = await fetch('/api/users');
        const users = await response.json();
        
        const list = document.getElementById('userSelectionList');
        list.innerHTML = '';
        
        users.forEach(user => {
            const li = document.createElement('li');
            li.innerHTML = `
                <img src="https://ui-avatars.com/api/?name=${user.username}" alt="${user.username}">
                <div>
                    <strong>${user.username}</strong>
                    <p>${user.bio || 'No bio'}</p>
                </div>
            `;
            li.addEventListener('click', () => {
                selectChat('direct', user.id, user.username);
                document.getElementById('userSelectionModal').style.display = 'none';
            });
            list.appendChild(li);
        });
    } catch (error) {
        console.error('Error loading user selection:', error);
    }
}

// Load member selection for group creation
async function loadMemberSelection() {
    try {
        const response = await fetch('/api/users');
        const users = await response.json();
        
        const container = document.getElementById('memberSelection');
        container.innerHTML = '';
        
        users.forEach(user => {
            const label = document.createElement('label');
            label.innerHTML = `
                <input type="checkbox" value="${user.id}">
                <span>${user.username}</span>
            `;
            container.appendChild(label);
        });
    } catch (error) {
        console.error('Error loading member selection:', error);
    }
}

// Handle group creation
document.getElementById('createGroupForm').addEventListener('submit', async function(e) {
    e.preventDefault();
    
    const name = document.getElementById('groupName').value.trim();
    const description = document.getElementById('groupDescription').value.trim();
    const memberIds = Array.from(document.querySelectorAll('#memberSelection input:checked'))
        .map(input => parseInt(input.value));
    
    if (!name) {
        alert('Group name is required');
        return;
    }
    
    try {
        const response = await fetch('/api/chat/group', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                name: name,
                description: description,
                member_ids: memberIds
            })
        });
        
        if (response.ok) {
            document.getElementById('createGroupModal').style.display = 'none';
            document.getElementById('createGroupForm').reset();
            loadGroups();
        } else {
            alert('Failed to create group');
        }
    } catch (error) {
        console.error('Error creating group:', error);
        alert('Error creating group');
    }
});

// Typing indicator
document.getElementById('messageInput').addEventListener('keyup', function() {
    if (currentChatType === 'direct') {
        handleTyping(this, currentChatId, 'typing');
    } else {
        handleTyping(this, currentChatId, 'typing_group');
    }
});

// Utility functions
function escapeHtml(text) {
    const map = {
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#039;'
    };
    return text.replace(/[&<>"']/g, m => map[m]);
}

// Refresh data periodically
setInterval(() => {
    loadRecentChats();
    loadGroups();
    loadOnlineUsers();
}, 30000); // Refresh every 30 seconds
