// Chatbot logic
let ws = null;
const chatWidget = document.getElementById('chat-widget');
const chatInput = document.getElementById('chat-input');
const chatMessages = document.getElementById('chat-messages');

function toggleChat() {
    if (!chatWidget) return;
    if (chatWidget.style.display === 'none' || chatWidget.style.display === '') {
        chatWidget.style.display = 'flex';
        connectWebSocket();

        // Add welcome message if chat is empty
        if (chatMessages.children.length === 0) {
            setTimeout(() => {
                addBotMessage("Hi there! 👋 Welcome to North Journey Partner. I'm your AI travel assistant. How can I help you explore Gilgit-Baltistan today?");
            }, 500);
        }
    } else {
        chatWidget.style.display = 'none';
    }
}

function addBotMessage(text) {
    const message = document.createElement('div');
    message.className = 'message bot';

    // Format text: convert \n to <br> and **bold** to <b>
    let formattedText = text.replace(/\n/g, '<br>')
        .replace(/\*\*(.*?)\*\*/g, '<b>$1</b>');

    message.innerHTML = formattedText;
    chatMessages.appendChild(message);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function showTypingIndicator() {
    const indicator = document.createElement('div');
    indicator.className = 'message bot typing-indicator';
    indicator.id = 'typing-indicator';
    indicator.innerHTML = '<span>.</span><span>.</span><span>.</span>';
    chatMessages.appendChild(indicator);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function removeTypingIndicator() {
    const indicator = document.getElementById('typing-indicator');
    if (indicator) indicator.remove();
}

function connectWebSocket() {
    if (ws) return;
    const clientId = Date.now();
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    ws = new WebSocket(`${protocol}//${window.location.host}/api/chatbot/ws/${clientId}`);

    ws.onmessage = function (event) {
        removeTypingIndicator();
        addBotMessage(event.data);
    };

    ws.onclose = function () {
        ws = null;
    };
}

function sendMessage() {
    if (!ws) connectWebSocket();
    const text = chatInput.value.trim();
    if (!text) return;

    const message = document.createElement('div');
    message.className = 'message user';
    message.textContent = text;
    chatMessages.appendChild(message);

    ws.send(text);
    chatInput.value = '';
    chatMessages.scrollTop = chatMessages.scrollHeight;

    // Show typing indicator after a short delay
    setTimeout(showTypingIndicator, 300);
}

if (chatInput) {
    chatInput.addEventListener("keypress", function (event) {
        if (event.key === "Enter") {
            sendMessage();
        }
    });
}
