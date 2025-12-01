const chatBody = document.getElementById("chatBody");
const userInput = document.getElementById("userInput");
const sendBtn = document.getElementById("sendBtn");

const sound = new Audio("/static/send.mp3");

/* Add bubble */
function addMessage(text, sender) {
    const div = document.createElement("div");
    div.classList.add("message", sender === "user" ? "user-message" : "bot-message");
    div.innerText = text;

    chatBody.appendChild(div);
    chatBody.scrollTop = chatBody.scrollHeight;
}

/* Typing bubble */
function showTyping() {
    const div = document.createElement("div");
    div.id = "typingIndicator";
    div.classList.add("message", "bot-message");

    div.innerHTML = `
        <div class="typing">
            <div class="dot"></div>
            <div class="dot"></div>
            <div class="dot"></div>
        </div>
    `;

    chatBody.appendChild(div);
    chatBody.scrollTop = chatBody.scrollHeight;
}

function removeTyping() {
    const t = document.getElementById("typingIndicator");
    if (t) t.remove();
}

async function sendMessage() {
    const text = userInput.value.trim();
    if (!text) return;

    addMessage(text, "user");
    sound.play();
    userInput.value = "";

    showTyping();

    try {
        const res = await fetch("http://127.0.0.1:5000/chat", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({ message: text })
        });

        const data = await res.json();

        removeTyping();
        addMessage(data.response, "bot");
    } 
    catch {
        removeTyping();
        addMessage("⚠ Não consegui conectar agora.", "bot");
    }

    chatBody.scrollTop = chatBody.scrollHeight;
}

userInput.addEventListener("keypress", e => {
    if (e.key === "Enter") sendMessage();
});

sendBtn.addEventListener("click", sendMessage);
