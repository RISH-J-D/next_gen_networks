const API_BASE = 'http://localhost:8000';
let isRunning = false;
let simulationInterval = null;

// Chart configuration
const ctx = document.getElementById('performanceChart').getContext('2d');
const performanceChart = new Chart(ctx, {
    type: 'line',
    data: {
        labels: [],
        datasets: [
            {
                label: 'Active Antennas',
                borderColor: '#39ff14',
                data: [],
                yAxisID: 'y'
            },
            {
                label: 'Traffic Load (%)',
                borderColor: '#0ea5e9',
                data: [],
                yAxisID: 'y1'
            }
        ]
    },
    options: {
        responsive: true,
        maintainAspectRatio: false,
        scales: {
            y: { type: 'linear', position: 'left', min: 0, max: 64 },
            y1: { type: 'linear', position: 'right', min: 0, max: 100, grid: { display: false } }
        },
        plugins: {
            legend: { labels: { color: '#94a3b8', font: { family: 'Outfit' } } }
        }
    }
});

// Initialize MIMO Grid
const gridContainer = document.getElementById('mimo-grid');
for (let i = 0; i < 64; i++) {
    const node = document.createElement('div');
    node.className = 'antenna-node';
    node.id = `node-${i}`;
    gridContainer.appendChild(node);
}

function updateGrid(activeCount) {
    for (let i = 0; i < 64; i++) {
        const node = document.getElementById(`node-${i}`);
        if (i < activeCount) {
            node.classList.add('active');
        } else {
            node.classList.remove('active');
        }
    }
}

async function fetchStatus() {
    try {
        const response = await fetch(`${API_BASE}/status`);
        const data = await response.json();
        
        document.getElementById('stat-antennas').textContent = data.active_antennas;
        document.getElementById('stat-traffic').textContent = (data.traffic_load * 100).toFixed(1) + '%';
        document.getElementById('stat-sinr').textContent = data.user_sinr.toFixed(1) + ' dB';
        document.getElementById('stat-power').textContent = data.energy_saved_pct.toFixed(1) + '%';
        
        updateGrid(data.active_antennas);
        
        // Update Chart
        const timeLabel = new Date().toLocaleTimeString();
        performanceChart.data.labels.push(timeLabel);
        performanceChart.data.datasets[0].data.push(data.active_antennas);
        performanceChart.data.datasets[1].data.push(data.traffic_load * 100);
        
        if (performanceChart.data.labels.length > 20) {
            performanceChart.data.labels.shift();
            performanceChart.data.datasets[0].data.shift();
            performanceChart.data.datasets[1].data.shift();
        }
        performanceChart.update();
    } catch (e) {
        console.error("Failed to fetch status", e);
    }
}

async function runStep() {
    if (!isRunning) return;
    try {
        await fetch(`${API_BASE}/step`, { method: 'POST' });
        await fetchStatus();
    } catch (e) {
        console.error("Step failed", e);
    }
}

// Event Listeners
document.getElementById('btn-start').onclick = () => {
    isRunning = true;
    document.getElementById('sim-status').textContent = 'SIMULATION: RUNNING';
    document.getElementById('sim-status').style.color = '#39ff14';
    if (!simulationInterval) {
        simulationInterval = setInterval(runStep, 1000);
    }
};

document.getElementById('btn-stop').onclick = () => {
    isRunning = false;
    document.getElementById('sim-status').textContent = 'SIMULATION: PAUSED';
    document.getElementById('sim-status').style.color = '#ef4444';
};

document.getElementById('btn-train').onclick = async () => {
    document.getElementById('sim-status').textContent = 'SIMULATION: TRAINING...';
    await fetch(`${API_BASE}/train`, { method: 'POST' });
    document.getElementById('sim-status').textContent = 'SIMULATION: TRAINED';
    await fetchStatus();
};

document.getElementById('btn-reset').onclick = async () => {
    await fetch(`${API_BASE}/reset`, { method: 'POST' });
    await fetchStatus();
    performanceChart.data.labels = [];
    performanceChart.data.datasets[0].data = [];
    performanceChart.data.datasets[1].data = [];
    performanceChart.update();
};

// Initial Load
fetchStatus();
