document.addEventListener("DOMContentLoaded", () => {
    const sendBtn = document.getElementById("sendBtn");
    const userInput = document.getElementById("userInput");
    const chatArea = document.getElementById("chatArea");

    async function handleSendMessage() {
        const messageText = userInput.value.trim();
        if (!messageText) return;

        // 1. Tampilkan pesan user ke layar chat
        appendMessage(messageText, "user-message");
        userInput.value = "";

        // 2. Tampilkan status loading sistem agen
        const loadingDiv = appendMessage("⏳ <i>Mengeksekusi Multi-Agent LangGraph & kalkulasi budget...</i>", "bot-message");

        try {
            // Mengirim data ke server backend FastAPI di port 8080
            const response = await fetch("http://127.0.0.1:8080/api/chat", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    message: messageText,
                    session_id: "trip_session_uir"
                })
            });

            if (!response.ok) {
                throw new Error("Gagal merespons dari server backend.");
            }

            const data = await response.json();
            
            // Masukkan balasan teks dari Gemini dan ubah format (\n) jadi line break HTML (<br>)
            loadingDiv.innerHTML = data.reply.replace(/\n/g, "<br>");
            chatArea.scrollTop = chatArea.scrollHeight;

        } catch (error) {
            loadingDiv.innerHTML = `❌ <b>Sistem Bermasalah:</b> ${error.message}. Harap jalankan file main.py terlebih dahulu lewat Git Bash.`;
        }
    }

    function appendMessage(text, className) {
        const msgDiv = document.createElement("div");
        msgDiv.className = `message ${className}`;
        msgDiv.innerHTML = text;
        chatArea.appendChild(msgDiv);
        chatArea.scrollTop = chatArea.scrollHeight;
        return msgDiv;
    }

    // Listener untuk tombol klik Rencanakan
    sendBtn.addEventListener("click", handleSendMessage);

    // Listener untuk tombol Enter di keyboard
    userInput.addEventListener("keypress", (e) => {
        if (e.key === "Enter" && !e.shiftKey) {
            e.preventDefault();
            handleSendMessage();
        }
    });
});