
async function startScan() {
    const targetIP = document.getElementById("targetIP").value.trim();
    const startPort = Number(document.getElementById("startPort").value);
    const endPort = Number(document.getElementById("endPort").value);

    const message = document.getElementById("scanMessage");
    const resultsDiv = document.getElementById("scanResults");
    const button = document.getElementById("startScanBtn");

    // Clear previous results
    resultsDiv.innerHTML = "";

    if (!targetIP) {
        message.textContent = "Please enter a target IP address.";
        return;
    }

    if (
        !Number.isInteger(startPort) ||
        !Number.isInteger(endPort) ||
        startPort < 1 ||
        endPort > 65535 ||
        startPort > endPort
    ) {
        message.textContent = "Please enter a valid port range.";
        return;
    }

    button.disabled = true;
    button.textContent = "Scanning...";
    message.textContent = "Scanning in progress. Please wait...";

    try {
        const response = await fetch("/api/scan", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                target_ip: targetIP,
                start_port: startPort,
                end_port: endPort
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Scan failed.");
        }

        message.textContent = data.message;

        resultsDiv.innerHTML = `
            <h5>Scan Results</h5>
            <p><strong>Target:</strong> ${data.target_ip}</p>
            <p><strong>Total Ports:</strong> ${data.total_ports}</p>
            <p><strong>Open Ports:</strong> ${data.open_ports}</p>
            <p><strong>Closed Ports:</strong> ${data.closed_ports}</p>
        `;

        const table = document.createElement("table");
        table.className = "table table-dark table-bordered mt-3";

        table.innerHTML = `
            <thead>
                <tr>
                    <th>Port</th>
                    <th>Status</th>
                </tr>
            </thead>
            <tbody>
                ${data.results.map(result => `
                    <tr>
                        <td>${result.port}</td>
                        <td>${result.status}</td>
                    </tr>
                `).join("")}
            </tbody>
        `;

        resultsDiv.appendChild(table);

    } catch (error) {
        message.textContent = error.message;
    } finally {
        button.disabled = false;
        button.textContent = "Start Scan";
    }
}


async function loadStats() {
    try {
        const response = await fetch("/api/stats");

        if (!response.ok) {
            throw new Error("Unable to load statistics");
        }

        const data = await response.json();

        document.getElementById("totalScans").textContent =
            data.total_scans;

        document.getElementById("openPorts").textContent =
            data.open_ports;

        document.getElementById("closedPorts").textContent =
            data.closed_ports;

    } catch (error) {
        console.error("Statistics error:", error);
    }
}

// Load statistics when the dashboard opens
document.addEventListener("DOMContentLoaded", loadStats);
