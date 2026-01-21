const statusEl = document.getElementById('connection-status');
const targetSlider = document.getElementById('target-slider');
const targetValue = document.getElementById('target-value');
const robotCanvas = document.getElementById('robot-canvas');
const ctx = robotCanvas.getContext('2d');

// Chart Setup
const chartCtx = document.getElementById('telemetry-chart').getContext('2d');
const telemetryChart = new Chart(chartCtx, {
    type: 'line',
    data: {
        labels: [],
        datasets: [{
            label: 'Position',
            borderColor: '#4caf50',
            data: [],
            tension: 0.1
        }, {
            label: 'Target',
            borderColor: '#f44336',
            data: [],
            borderDash: [5, 5],
            tension: 0
        }]
    },
    options: {
        responsive: true,
        maintainAspectRatio: false,
        animation: false,
        scales: {
            x: { display: false },
            y: { suggestedMin: -10, suggestedMax: 10 }
        }
    }
});

// WebSocket Setup
const ws = new WebSocket(`ws://${window.location.host}/ws`);

ws.onopen = () => {
    statusEl.textContent = 'Connected';
    statusEl.className = 'status connected';
};

ws.onclose = () => {
    statusEl.textContent = 'Disconnected';
    statusEl.className = 'status disconnected';
};

ws.onmessage = (event) => {
    const data = JSON.parse(event.data);
    updateDashboard(data);
};

// Controls
targetSlider.addEventListener('input', (e) => {
    targetValue.textContent = e.target.value;
    // Send command to robot
    ws.send(JSON.stringify({ type: 'target', value: parseFloat(e.target.value) }));
});

const virtualBtn = document.getElementById('virtual-btn');
virtualBtn.addEventListener('mousedown', () => {
    ws.send(JSON.stringify({ type: 'button', id: 'virtual_btn', pressed: true }));
});
virtualBtn.addEventListener('mouseup', () => {
    ws.send(JSON.stringify({ type: 'button', id: 'virtual_btn', pressed: false }));
});
virtualBtn.addEventListener('mouseleave', () => {
    ws.send(JSON.stringify({ type: 'button', id: 'virtual_btn', pressed: false }));
});

// Visualization Loop
function updateDashboard(data) {
    // Update Chart
    if (telemetryChart.data.labels.length > 100) {
        telemetryChart.data.labels.shift();
        telemetryChart.data.datasets[0].data.shift();
        telemetryChart.data.datasets[1].data.shift();
    }

    const now = new Date().toLocaleTimeString();
    telemetryChart.data.labels.push(now);
    telemetryChart.data.datasets[0].data.push(data.position);
    telemetryChart.data.datasets[1].data.push(data.target);
    telemetryChart.update('none'); // 'none' mode for performance

    // Draw Robot (Simple 1D slider representation)
    drawRobot(data.position, data.target);
}

function drawRobot(pos, target) {
    const w = robotCanvas.width;
    const h = robotCanvas.height;
    const scale = 2; // pixels per unit
    const center = w / 2;

    ctx.clearRect(0, 0, w, h);

    // Draw track
    ctx.strokeStyle = '#555';
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(0, h / 2);
    ctx.lineTo(w, h / 2);
    ctx.stroke();

    // Draw Target
    const targetX = center + (target * scale);
    ctx.fillStyle = 'rgba(244, 67, 54, 0.5)';
    ctx.fillRect(targetX - 2, h / 2 - 20, 4, 40);

    // Draw Robot
    const robotX = center + (pos * scale);
    ctx.fillStyle = '#4caf50';
    ctx.fillRect(robotX - 10, h / 2 - 10, 20, 20);
}
