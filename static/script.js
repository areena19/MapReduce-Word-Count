document.addEventListener('DOMContentLoaded', () => {
    // --- Element Selections ---
    const form = document.getElementById('upload-form');
    const fileInput = document.getElementById('file-input');
    const fileLabel = document.getElementById('file-label');
    const statusMessage = document.getElementById('status-message');
    const submitBtn = document.getElementById('submit-btn');
    const modeSelect = document.getElementById('mode-select'); // Get the new dropdown menu

    // Results and Visualization Elements
    const resultsSection = document.getElementById('results-section');
    const resultsBody = document.getElementById('results-body');
    const statsContainer = document.getElementById('stats-container');
    const mapperContainer = document.getElementById('mapper-container');
    const allNodes = document.querySelectorAll('.flow-node');

    // --- Event Listeners ---

    // Update file label text when a file is chosen
    fileInput.addEventListener('change', () => {
        if (fileInput.files.length > 0) {
            fileLabel.textContent = fileInput.files[0].name;
        } else {
            fileLabel.textContent = 'Choose a .txt file...';
        }
    });

    // A single listener for the form's 'submit' event
    form.addEventListener('submit', (event) => {
        // Prevent the browser's default behavior of reloading the page
        event.preventDefault(); 
        
        if (!fileInput.files || fileInput.files.length === 0) {
            showStatus('Please select a file first.', 'error');
            return;
        }

        // Get the data from the form and the selected URL from the dropdown
        const formData = new FormData(form);
        const selectedUrl = modeSelect.value; 

        // Reset the UI and show a loading message
        resetUI();
        showStatus('Processing... This may take a moment.', 'loading');
        submitBtn.disabled = true;

        // Send the request to the selected backend endpoint
        fetch(selectedUrl, {
            method: 'POST',
            body: formData
        })
        .then(response => {
            if (!response.ok) {
                // If the server returns an error, try to parse the JSON message
                return response.json().then(err => {
                    throw new Error(err.message || `Server error: ${response.status}`);
                });
            }
            return response.json();
        })
        .then(data => {
            if (data.status === 'success') {
                showStatus('Processing complete!', 'success');
                updateVisualization(data.metadata);
                populateResults(data.result);
            } else {
                // Handle application-specific errors from the backend
                throw new Error(data.message || 'An unknown error occurred.');
            }
        })
        .catch(error => {
            console.error('Error:', error);
            showStatus(`Error: ${error.message}`, 'error');
            allNodes.forEach(node => node.classList.remove('active'));
        })
        .finally(() => {
            // Re-enable the submit button whether the process succeeded or failed
            submitBtn.disabled = false;
        });
    });

    // --- UI Update Functions ---

    function resetUI() {
        resultsSection.style.display = 'none';
        resultsBody.innerHTML = '';
        statsContainer.innerHTML = '';
        mapperContainer.innerHTML = '';
        statusMessage.textContent = '';
        statusMessage.className = '';
        allNodes.forEach(node => node.classList.remove('active', 'complete'));
    }

    function showStatus(message, type) {
        statusMessage.textContent = message;
        statusMessage.className = `status-${type}`;
    }

    function updateVisualization(metadata) {
        document.getElementById('node-input').classList.add('complete');
        document.getElementById('node-map').classList.add('complete');
        document.getElementById('node-reduce').classList.add('complete');
        document.getElementById('node-output').classList.add('complete');
    
        let visualLabel = 'Worker'; 
        let statsLabel = 'Workers Used'; 
        if (metadata.mode === 'In-Memory Parallel') {
            visualLabel = 'Core';
            statsLabel = 'Cores Used';
        }
    
        mapperContainer.innerHTML = ''; 

        for (let i = 0; i < metadata.workers_used; i++) {
            const workerNode = document.createElement('div');
            workerNode.className = 'mapper-worker';
            workerNode.textContent = `${visualLabel} ${i + 1}`; 
            mapperContainer.appendChild(workerNode);
        }
    
        statsContainer.innerHTML = `
            <p><strong>Processing Mode:</strong> ${metadata.mode}</p>
            <p><strong>Time Taken:</strong> ${metadata.processing_time}s</p>
            <p><strong>${statsLabel}:</strong> ${metadata.workers_used}</p> 
            <p><strong>Data Chunks:</strong> ${metadata.chunks_created}</p>
            <p><strong>Unique Words Found:</strong> ${metadata.unique_words}</p>
        `;
    }
    
    function populateResults(result) {
        resultsBody.innerHTML = ''; // Clear previous results
        if (result.length === 0) {
            resultsBody.innerHTML = '<tr><td colspan="2">No words found.</td></tr>';
        } else {
            // To prevent browser lag, only display the top 1000 results
            const limitedResult = result.slice(0, 1000);
            limitedResult.forEach(item => {
                const row = document.createElement('tr');
                row.innerHTML = `<td>${item[0]}</td><td>${item[1]}</td>`;
                resultsBody.appendChild(row);
            });
        }
        resultsSection.style.display = 'block';
    }
});