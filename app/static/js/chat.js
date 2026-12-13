document.addEventListener('DOMContentLoaded', () => {
    const chatToggle = document.getElementById('chat-toggle');
    const chatPanel = document.getElementById('chat-panel');
    const chatClose = document.getElementById('chat-close');
    const chatMessages = document.getElementById('chat-messages');
    const chatForm = document.getElementById('chat-form');
    const chatInput = document.getElementById('chat-input');
    const typingIndicator = document.getElementById('typing-indicator');
    
    let chatHistory = []; // История сообщений для контекста

    // Открытие/закрытие панели
    chatToggle.addEventListener('click', () => chatPanel.classList.toggle('open'));
    chatClose.addEventListener('click', () => chatPanel.classList.remove('open'));

    function scrollToBottom() {
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    function addMessage(text, sender, isError = false) {
        const msgDiv = document.createElement('div');
        msgDiv.classList.add('message', sender);
        if (isError) msgDiv.classList.add('error');
        msgDiv.textContent = text;
        chatMessages.appendChild(msgDiv);
        scrollToBottom();
    }

    // Отправка сообщения
    chatForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const message = chatInput.value.trim();
        if (!message) return;

        addMessage(message, 'user');
        chatHistory.push({ role: 'user', content: message });
        chatInput.value = '';

        typingIndicator.style.display = 'flex';

        try {
            // Берем токен из localStorage
            const token = localStorage.getItem('jwt_token');
            
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: { 
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${token}` // Передаем токен для защиты!
                },
                body: JSON.stringify({ messages: chatHistory }) // Передаем ВСЮ историю
            });

            if (!response.ok) {
                throw new Error(`Ошибка сервера: ${response.status}`);
            }

            const data = await response.json();
            const reply = data.reply;

            typingIndicator.style.display = 'none';
            addMessage(reply, 'ai');
            chatHistory.push({ role: 'assistant', content: reply });

        } catch (error) {
            typingIndicator.style.display = 'none';
            addMessage(`Ошибка: ${error.message}`, 'ai', true);
        }
    });
});