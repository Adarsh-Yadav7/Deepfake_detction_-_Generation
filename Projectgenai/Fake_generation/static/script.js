function openTab(tabName, event) {
    // Hide all tab contents
    const tabContents = document.querySelectorAll('.tab-content');
    tabContents.forEach(tab => tab.classList.remove('active'));
    
    // Remove active class from all buttons
    const tabButtons = document.querySelectorAll('.tab-btn');
    tabButtons.forEach(btn => btn.classList.remove('active'));
    
    // Show selected tab and activate button
    document.getElementById(tabName).classList.add('active');
    event.currentTarget.classList.add('active');
}

// Handle form submissions
document.getElementById('generateForm').addEventListener('submit', async function(e) {
    e.preventDefault();
    
    const formData = new FormData(this);
    const resultDiv = document.getElementById('generateResult');
    resultDiv.innerHTML = '<div class="loading">Generating deepfake...</div>';
    
    try {
        const response = await fetch('/generate', {
            method: 'POST',
            body: formData
        });
        
        // Check if response is OK
        if (!response.ok) {
            throw new Error(`Server error: ${response.status} ${response.statusText}`);
        }
        
        const data = await response.json();
        
        if (data.success) {
            resultDiv.className = 'result success';
            resultDiv.innerHTML = `
                <h3>✅ ${data.message}</h3>
                <img src="${data.result_url}" alt="Generated Deepfake">
                <p><a href="${data.result_url}" download>Download Result</a></p>
            `;
        } else {
            resultDiv.className = 'result error';
            resultDiv.innerHTML = `<h3>❌ Error: ${data.error}</h3>`;
        }
    } catch (error) {
        resultDiv.className = 'result error';
        resultDiv.innerHTML = `<h3>❌ Network Error: ${error.message}</h3>`;
        console.error('Generate error:', error);
    }
});

document.getElementById('detectForm').addEventListener('submit', async function(e) {
    e.preventDefault();
    
    const formData = new FormData(this);
    const resultDiv = document.getElementById('detectResult');
    resultDiv.innerHTML = '<div class="loading">Analyzing image...</div>';
    
    try {
        const response = await fetch('/detect', {
            method: 'POST',
            body: formData
        });
        
        // Check if response is OK
        if (!response.ok) {
            throw new Error(`Server error: ${response.status} ${response.statusText}`);
        }
        
        const data = await response.json();
        
        if (data.success) {
            resultDiv.className = 'result success';
            resultDiv.innerHTML = `
                <h3>🔍 Analysis Result: ${data.result}</h3>
                <p><strong>Confidence:</strong> ${data.confidence.toFixed(2)}%</p>
                <img src="${data.image_url}" alt="Analyzed Image">
                <p>${getAnalysisMessage(data.result, data.confidence)}</p>
            `;
        } else {
            resultDiv.className = 'result error';
            resultDiv.innerHTML = `<h3>❌ Error: ${data.error}</h3>`;
        }
    } catch (error) {
        resultDiv.className = 'result error';
        resultDiv.innerHTML = `<h3>❌ Network Error: ${error.message}</h3>`;
        console.error('Detect error:', error);
    }
});

function getAnalysisMessage(result, confidence) {
    if (result && result.includes('FAKE')) {
        return `This image appears to be manipulated with ${confidence.toFixed(2)}% confidence.`;
    } else if (result && result.includes('REAL')) {
        return `This image appears to be authentic with ${confidence.toFixed(2)}% confidence.`;
    } else {
        return `The analysis is inconclusive. Manual review recommended.`;
    }
}

// Initialize first tab as active and set up event listeners
document.addEventListener('DOMContentLoaded', function() {
    // Set first tab as active
    document.querySelector('.tab-btn').classList.add('active');
    document.querySelector('.tab-content').classList.add('active');
    
    // Add click event listeners to tab buttons
    const tabButtons = document.querySelectorAll('.tab-btn');
    tabButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            const tabName = this.getAttribute('onclick').match(/'([^']+)'/)[1];
            openTab(tabName, e);
        });
    });
});