// static/script.js
console.log("Script loaded!");

const messageInput = document.getElementById('message');
const nameInput = document.getElementById('name');
const messageList = document.getElementById('messagelist');
const submitBtn = document.querySelector('button');

async function loadMessages() {
    try {
        const response = await fetch('/api/messages');
        const messages = await response.json();
        
        messageList.innerHTML = '';
        messages.reverse().forEach(message => addMessageToDOM(message));
    } catch (error) {
        console.error('Ошибка загрузки сообщений:', error);
    }
}

function addMessageToDOM(message) {
    const card = document.createElement('div');
    card.className = 'card';
    card.innerHTML = `
        <p class="card-text">${message.text}</p>
        <span class="card-author">— ${message.author}</span>
        <span class="card-date">${message.date || new Date().toLocaleString()}</span>
        <hr>
    `;
    messageList.prepend(card);
}

submitBtn.addEventListener('click', async () => {
    const text = messageInput.value.trim();
    const name = nameInput.value.trim();

    if (text === '') {
        alert('Сначала введи текст сообщения!');
        return;
    }

    try {
        const response = await fetch('/api/messages', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                text: text,
                author: name || 'Аноним'
            })
        });

        if (response.ok) {
            const newMessage = await response.json();
            addMessageToDOM(newMessage);
            messageInput.value = '';
            nameInput.value = '';
        } else {
            alert('Ошибка при отправке сообщения');
        }
    } catch (error) {
        console.error('Ошибка:', error);
        alert('Не удалось отправить сообщение');
    }
});

loadMessages();