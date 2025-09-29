const chatBody = document.getElementById("chat-body");
const input = document.getElementById("chat-input");
const sendBtn = document.getElementById("send-btn");

function appendMessage(text, sender) {
  const row = document.createElement("div");
  row.classList.add("chat-row", sender);
  row.innerHTML = `<div class="bubble">${text}</div>`;
  chatBody.appendChild(row);
  chatBody.scrollTop = chatBody.scrollHeight;
}

sendBtn.addEventListener("click", async () => {
  const message = input.value.trim();
  if (!message) return;

  // Hiển thị tin nhắn user
  appendMessage(message, "user");
  input.value = "";

  // Thêm hiệu ứng bot đang gõ
  const typingEl = document.createElement("div");
  typingEl.classList.add("chat-row", "bot");
  typingEl.innerHTML = `
    <div class="typing">
      <div class="dot"></div>
      <div class="dot"></div>
      <div class="dot"></div>
    </div>
  `;
  chatBody.appendChild(typingEl);
  chatBody.scrollTop = chatBody.scrollHeight;

  // Gọi API Flask
  const res = await fetch("/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message })
  });
  const data = await res.json();

  // Xóa typing
  typingEl.remove();

  // Hiển thị trả lời bot
  appendMessage(data.reply, "bot");
});

// Enter để gửi
input.addEventListener("keypress", (e) => {
  if (e.key === "Enter") sendBtn.click();
});
