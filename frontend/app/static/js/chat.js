
document.addEventListener('DOMContentLoaded', function () {
    // Create Chat Widget Elements dynamically or look for them if they exist
    // Check if widget already exists to avoid duplicates
    if (document.getElementById('marketprice-chat-widget')) return;

    const chatWidgetHTML = `
    <div id="marketprice-chat-widget" class="chat-widget">
        <button id="chat-toggle-btn" class="chat-toggle-btn shadow-lg">
            <i class="bi bi-chat-dots-fill fs-4"></i>
        </button>
        
        <div id="chat-window" class="chat-window shadow-lg d-none">
            <div class="chat-header d-flex justify-content-between align-items-center p-3 text-white">
                <div class="d-flex align-items-center gap-2">
                    <i class="bi bi-robot fs-5"></i>
                    <span class="fw-bold">Assistant MarketPrice</span>
                </div>
                <button id="chat-close-btn" class="btn btn-sm text-white">
                    <i class="bi bi-x-lg"></i>
                </button>
            </div>
            
            <div id="chat-messages" class="chat-messages p-3">
                <div class="message bot-message mb-3">
                    <div class="message-content p-2 rounded-3 bg-light">
                        Bonjour ! Je suis l'assistant IA de MarketPrice. Posez-moi une question sur les prix du marché.
                    </div>
                </div>
            </div>
            
            <div class="chat-input p-3 border-top bg-white">
                <form id="chat-form" class="d-flex gap-2">
                    <input type="text" id="chat-input-field" class="form-control form-control-sm" placeholder="Ex: Prix du riz..." required>
                    <button type="submit" class="btn btn-primary btn-sm">
                        <i class="bi bi-send-fill"></i>
                    </button>
                </form>
            </div>
        </div>
    </div>
    `;

    // Append to body
    document.body.insertAdjacentHTML('beforeend', chatWidgetHTML);

    // Elements
    const toggleBtn = document.getElementById('chat-toggle-btn');
    const closeBtn = document.getElementById('chat-close-btn');
    const chatWindow = document.getElementById('chat-window');
    const chatForm = document.getElementById('chat-form');
    const itemsList = document.getElementById('chat-messages');

    // Toggle Chat
    function toggleChat() {
        chatWindow.classList.toggle('d-none');
        chatWindow.classList.toggle('animate-slide-up');
    }

    toggleBtn.addEventListener('click', toggleChat);
    closeBtn.addEventListener('click', toggleChat);

    // Send Message
    chatForm.addEventListener('submit', async function (e) {
        e.preventDefault();
        const inputField = document.getElementById('chat-input-field');
        const message = inputField.value.trim();

        if (!message) return;

        // Add user message
        addMessage(message, 'user');
        inputField.value = '';

        // Show typing indicator
        const typingId = addTypingIndicator();

        try {
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ message: message })
            });

            const data = await response.json();

            // Remove typing indicator
            removeMessage(typingId);

            // Add bot response
            addMessage(data.response, 'bot');

        } catch (error) {
            console.error('Error:', error);
            removeMessage(typingId);
            addMessage("Désolé, une erreur est survenue. Veuillez réessayer.", 'bot');
        }
    });

    function addMessage(text, sender) {
        const div = document.createElement('div');
        div.className = `message ${sender}-message mb-3 d-flex ${sender === 'user' ? 'justify-content-end' : 'justify-content-start'}`;

        const content = document.createElement('div');
        content.className = `message-content p-2 rounded-3 ${sender === 'user' ? 'bg-primary text-white' : 'bg-light text-dark'}`;
        content.style.maxWidth = '80%';
        content.textContent = text;

        div.appendChild(content);
        itemsList.appendChild(div);
        itemsList.scrollTop = itemsList.scrollHeight;
    }

    function addTypingIndicator() {
        const id = 'typing-' + Date.now();
        const div = document.createElement('div');
        div.id = id;
        div.className = 'message bot-message mb-3 d-flex justify-content-start';

        div.innerHTML = `
            <div class="message-content p-2 rounded-3 bg-light text-muted fst-italic">
                <small>En train d'écrire...</small>
            </div>
        `;

        itemsList.appendChild(div);
        itemsList.scrollTop = itemsList.scrollHeight;
        return id;
    }

    function removeMessage(id) {
        const el = document.getElementById(id);
        if (el) el.remove();
    }
});
