var socket = io();

// Send message
function sendMsg() {
    let msgInput = document.getElementById("msg");
    let msg = msgInput.value;

    if (msg.trim() !== "") {
        socket.send(msg);
        msgInput.value = "";
    }
}

// Receive message
socket.on('message', function(data) {
    let li = document.createElement("li");
    li.innerText = data.user + ": " + data.msg + " (" + data.time + ")";
    document.getElementById("messages").appendChild(li);

    // Auto scroll
    let msgBox = document.getElementById("messages");
    msgBox.scrollTop = msgBox.scrollHeight;
});