function setMode(mode) {
    fetch('/set_mode', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ mode: mode })
    })
    .then(res => res.json())
    .then(data => console.log("Mode changed:", data));
}