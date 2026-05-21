// static/js/chat.js

document.addEventListener("DOMContentLoaded", function () {
    const chatForm = document.getElementById("chat-form");
    const chatInput = document.getElementById("chat-input");
    const chatWindow = document.getElementById("chat-window");
    const themeToggle = document.getElementById("theme-toggle");
    const typingIndicator = document.getElementById("typing-indicator");

    /* ------------------- CHAT LOGIC ------------------- */

    if (chatForm && chatInput && chatWindow) {
        chatForm.addEventListener("submit", async function (e) {
            e.preventDefault();
            const text = chatInput.value.trim();
            if (!text) return;

            addMessage("user", text);
            chatInput.value = "";

            // Show "bot is typing..."
            showTyping(true);

            try {
                const res = await fetch("/chat", {
                    method: "POST",
                    headers: {"Content-Type": "application/json"},
                    body: JSON.stringify({message: text})
                });

                const data = await res.json();

                // Hide typing indicator when response arrives
                showTyping(false);

                if (data.error) {
                    addMessage("bot", "Sorry, something went wrong.");
                } else {
                    let reply = data.reply;
                    if (data.tip) {
                        reply += "<br><span class='tip'>Tip: " + data.tip + "</span>";
                    }
                    addMessage("bot", reply);
                }
            } catch (err) {
                showTyping(false);
                addMessage("bot", "I couldn't reach the server. Please try again.");
            }
        });

        function addMessage(sender, text) {
            const msgDiv = document.createElement("div");
            msgDiv.classList.add("chat-message", sender);

            const bubble = document.createElement("div");
            bubble.classList.add("bubble");
            bubble.innerHTML = text;

            msgDiv.appendChild(bubble);
            chatWindow.appendChild(msgDiv);
            chatWindow.scrollTop = chatWindow.scrollHeight;
        }

        function showTyping(isTyping) {
            if (!typingIndicator) return;

            if (isTyping) {
                typingIndicator.classList.remove("hidden");
                // small fade-in effect
                requestAnimationFrame(() => {
                    typingIndicator.style.opacity = "1";
                    typingIndicator.style.transform = "translateY(0)";
                });
            } else {
                typingIndicator.style.opacity = "0";
                typingIndicator.style.transform = "translateY(4px)";
                // fully hide after animation
                setTimeout(() => {
                    typingIndicator.classList.add("hidden");
                }, 180);
            }
        }
    }

    /* ------------------- THEME TOGGLE LOGIC ------------------- */

    const savedTheme = localStorage.getItem("theme"); // "light" or "dark"

    if (savedTheme === "light") {
        document.body.classList.add("light-mode");
        if (themeToggle) themeToggle.textContent = "☀️";
    } else {
        document.body.classList.remove("light-mode");
        if (themeToggle) themeToggle.textContent = "🌙";
    }

    if (themeToggle) {
        themeToggle.addEventListener("click", function () {
            const isLightNow = document.body.classList.toggle("light-mode");

            if (isLightNow) {
                themeToggle.textContent = "☀️";
                localStorage.setItem("theme", "light");
            } else {
                themeToggle.textContent = "🌙";
                localStorage.setItem("theme", "dark");
            }
        });
    }
});
