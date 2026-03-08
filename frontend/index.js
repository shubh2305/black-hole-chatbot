const socket = io.connect("http://localhost:5000/");
const loader = `<div id="loading-container"><span>AI is thinking</span> <div class="loader"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200"><circle fill="#FF156D" stroke="#FF156D" stroke-width="15" r="15" cx="40" cy="100"><animate attributeName="opacity" calcMode="spline" dur="2" values="1;0;1;" keySplines=".5 0 .5 1;.5 0 .5 1" repeatCount="indefinite" begin="-.4"></animate></circle><circle fill="#FF156D" stroke="#FF156D" stroke-width="15" r="15" cx="100" cy="100"><animate attributeName="opacity" calcMode="spline" dur="2" values="1;0;1;" keySplines=".5 0 .5 1;.5 0 .5 1" repeatCount="indefinite" begin="-.2"></animate></circle><circle fill="#FF156D" stroke="#FF156D" stroke-width="15" r="15" cx="160" cy="100"><animate attributeName="opacity" calcMode="spline" dur="2" values="1;0;1;" keySplines=".5 0 .5 1;.5 0 .5 1" repeatCount="indefinite" begin="0"></animate></circle></svg></div></div>`;

const chatMessages = document.getElementById('chat-messages');
// socket.on('connect', () => {
//     console.log('Frontend connection initiated...');
// });
socket.on('server_response', (message) => {
    console.log("Server response: ", message.data);
});
socket.on('send_response', (message) => {
    const loadingContainer = document.getElementById('loading-container');
    loadingContainer.remove();
    chatMessages.innerHTML += `AI: <div class="message ai-message">${message.data}</div>`;
});
document.getElementById('send-button').addEventListener('click', () => {
    const query = document.getElementById('query-input').value;
    chatMessages.innerHTML += `You: <div class="message user-message">${query}</div>`;
    chatMessages.innerHTML += loader;
    socket.emit('ask_query', {data: query});
});