// Theme and Chart Configuration
const categoryFeatures = {
    mobile: [
        { id: 'battery', label: 'Battery Capacity (mAh)', min: 2000, max: 7000, default: 4500 },
        { id: 'camera', label: 'Camera Quality (MP)', min: 8, max: 200, default: 48 },
        { id: 'ram', label: 'RAM (GB)', min: 2, max: 24, default: 8 },
        { id: 'storage', label: 'Storage (GB)', min: 32, max: 1024, default: 128 },
        { id: 'display', label: 'Display Size (inches)', min: 4, max: 8, step: 0.1, default: 6.7 }
    ],
    bag: [
        { id: 'capacity', label: 'Capacity (Liters)', min: 5, max: 100, default: 25 },
        { id: 'weight', label: 'Weight (kg)', min: 0.2, max: 5, step: 0.1, default: 0.8 },
        { id: 'waterproof', label: 'Waterproof Rating', type: 'select', options: ['None', 'Basic', 'IPX4', 'IPX7'] }
    ],
    electronics: [
        { id: 'power', label: 'Power Consumption (W)', min: 5, max: 2000, default: 65 },
        { id: 'performance', label: 'Performance Rating (1-10)', min: 1, max: 10, default: 7 },
        { id: 'warranty', label: 'Warranty (Months)', min: 0, max: 60, default: 12 }
    ]
};

let gaugeChart = null;
let importanceChart = null;

// DOM Elements
const categorySelect = document.getElementById('product-category');
const dynamicFeatures = document.getElementById('dynamic-features');
const productForm = document.getElementById('product-form');
const budgetVal = document.getElementById('budget-val');
const budgetSlider = document.getElementById('marketing-budget');

// Functions
const updateBudgetDisplay = () => {
    budgetVal.textContent = `$${budgetSlider.value}K`;
};

const renderDynamicFeatures = (category) => {
    dynamicFeatures.innerHTML = '';
    const features = categoryFeatures[category] || [];

    features.forEach(feat => {
        const group = document.createElement('div');
        group.className = 'form-group';

        const label = document.createElement('label');
        label.textContent = feat.label;
        group.appendChild(label);

        if (feat.type === 'select') {
            const select = document.createElement('select');
            select.id = `feat-${feat.id}`;
            feat.options.forEach(opt => {
                const o = document.createElement('option');
                o.value = opt.toLowerCase();
                o.textContent = opt;
                select.appendChild(o);
            });
            group.appendChild(select);
        } else {
            const input = document.createElement('input');
            input.type = feat.step ? 'number' : 'range';
            if (input.type === 'range') input.className = 'feature-slider';
            input.id = `feat-${feat.id}`;
            input.min = feat.min;
            input.max = feat.max;
            input.step = feat.step || 1;
            input.value = feat.default;

            const valDisplay = document.createElement('div');
            valDisplay.style.fontSize = '0.75rem';
            valDisplay.style.textAlign = 'right';
            valDisplay.style.marginTop = '0.25rem';
            valDisplay.id = `val-${feat.id}`;
            valDisplay.textContent = feat.default + (feat.id === 'battery' ? ' mAh' : (feat.id === 'ram' || feat.id === 'storage' ? ' GB' : ''));

            input.oninput = () => {
                valDisplay.textContent = input.value + (feat.id === 'battery' ? ' mAh' : (feat.id === 'ram' || feat.id === 'storage' ? ' GB' : ''));
            };

            group.appendChild(input);
            group.appendChild(valDisplay);
        }

        dynamicFeatures.appendChild(group);
    });
};

const initCharts = (successProb, importanceData) => {
    const ctxGauge = document.getElementById('gaugeChart').getContext('2d');
    const ctxImp = document.getElementById('importanceChart').getContext('2d');

    // Destroy existing charts if they exist
    if (gaugeChart) gaugeChart.destroy();
    if (importanceChart) importanceChart.destroy();

    // Gauge Chart (Donut)
    gaugeChart = new Chart(ctxGauge, {
        type: 'doughnut',
        data: {
            datasets: [{
                data: [successProb, 100 - successProb],
                backgroundColor: ['#4f46e5', '#e2e8f0'],
                borderWidth: 0,
                circumference: 180,
                rotation: 270,
            }]
        },
        options: {
            cutout: '80%',
            plugins: { legend: { display: false }, tooltip: { enabled: false } },
            responsive: true,
            maintainAspectRatio: true
        }
    });

    // Importance Chart (Horizontal Bar)
    importanceChart = new Chart(ctxImp, {
        type: 'bar',
        data: {
            labels: importanceData.labels,
            datasets: [{
                label: 'Importance %',
                data: importanceData.values,
                backgroundColor: '#4f46e5',
                borderRadius: 8,
                barThickness: 20
            }]
        },
        options: {
            indexAxis: 'y',
            plugins: { legend: { display: false } },
            scales: {
                x: { beginAtZero: true, max: 100, display: false },
                y: { grid: { display: false }, ticks: { font: { size: 10, weight: 'bold' } } }
            },
            responsive: true,
            maintainAspectRatio: false
        }
    });
};

// Event Listeners
categorySelect.addEventListener('change', (e) => renderDynamicFeatures(e.target.value));
budgetSlider.addEventListener('input', updateBudgetDisplay);

productForm.addEventListener('submit', async (e) => {
    e.preventDefault();

    // UI Loading state
    const btn = e.target.querySelector('button');
    const originalBtnHtml = btn.innerHTML;
    btn.innerHTML = '<i data-lucide="loader-2" class="spin"></i> Analyzing...';
    lucide.createIcons();

    // Gather feature data from dynamic inputs
    const features = {};
    dynamicFeatures.querySelectorAll('input, select').forEach(input => {
        const id = input.id.replace('feat-', '');
        features[id] = input.type === 'number' || input.type === 'range' ? parseFloat(input.value) : input.value;
    });

    try {
        const response = await fetch('http://localhost:8000/predict', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                name: document.getElementById('product-name').value,
                category: categorySelect.value,
                price: parseFloat(document.getElementById('product-price').value),
                marketing_budget: parseFloat(budgetSlider.value),
                features: features
            })
        });

        if (!response.ok) throw new Error('Backend offline');

        const data = await response.json();

        document.getElementById('welcome-message').style.display = 'none';
        document.getElementById('results-content').style.display = 'block';

        document.getElementById('success-prob').textContent = `${data.success_probability}%`;

        const risk = document.getElementById('risk-level');
        risk.textContent = `${data.risk_level} Risk`;
        risk.className = `risk-badge risk-${data.risk_level.toLowerCase()}`;

        // Market Signals Update
        document.getElementById('sentiment-val').textContent = `Score: ${data.market_signals.sentiment.toFixed(2)}`;
        document.getElementById('sentiment-bar').style.width = `${data.market_signals.sentiment * 100}%`;

        document.getElementById('demand-val').textContent = data.market_signals.demand > 70 ? 'High' : 'Moderate';
        document.getElementById('demand-bar').style.width = `${data.market_signals.demand}%`;

        document.getElementById('recommendation-text').textContent = data.recommendation;
        document.getElementById('viability-score').textContent = data.viability_score;

        const importanceData = {
            labels: Object.keys(data.feature_importance),
            values: Object.values(data.feature_importance).map(v => v * 100)
        };

        initCharts(data.success_probability, importanceData);

    } catch (err) {
        console.warn("Backend not detected. Falling back to frontend simulation...");
        // Fallback to simulation logic
        document.getElementById('welcome-message').style.display = 'none';
        document.getElementById('results-content').style.display = 'block';

        const prob = Math.floor(Math.random() * 40) + 50;
        document.getElementById('success-prob').textContent = `${prob}%`;

        const risk = document.getElementById('risk-level');
        risk.textContent = prob > 75 ? 'Low Risk' : 'Moderate Risk';
        risk.className = prob > 75 ? 'risk-badge risk-low' : 'risk-badge risk-moderate';

        const importanceData = {
            labels: ['Price', 'Budget', 'Spec Match', 'Competition', 'Market Sentiment'],
            values: [25, 30, 15, 10, 20]
        };

        initCharts(prob, importanceData);
        document.getElementById('viability-score').textContent = (prob / 10).toFixed(1);
    } finally {
        btn.innerHTML = originalBtnHtml;
        lucide.createIcons();
    }
});

// Initialize
renderDynamicFeatures('mobile');
updateBudgetDisplay();
