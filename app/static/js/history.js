
async function loadHistory() {
    const tableBody = document.getElementById("historyTable");

    try {
        const response = await fetch("/api/history");

        if (!response.ok) {
            throw new Error("Unable to load scan history.");
        }

        const data = await response.json();

        tableBody.innerHTML = "";

        if (data.history.length === 0) {
            const row = document.createElement("tr");
            const cell = document.createElement("td");

            cell.colSpan = 7;
            cell.textContent = "No scan history available.";

            row.appendChild(cell);
            tableBody.appendChild(row);
            return;
        }

        data.history.forEach(scan => {
            const row = document.createElement("tr");

            const values = [
                scan.id,
                scan.target_ip,
                scan.total_ports,
                scan.open_ports,
                scan.closed_ports,
                scan.scan_date
            ];

            values.forEach(value => {
                const cell = document.createElement("td");
                cell.textContent = value;
                row.appendChild(cell);
            });

            // Create Action column
            const actionCell = document.createElement("td");

            const deleteButton = document.createElement("button");

            deleteButton.textContent = "Delete";
            deleteButton.className = "btn btn-danger btn-sm";

            deleteButton.addEventListener("click", async function () {

                const confirmDelete = confirm(
                    "Are you sure you want to delete this scan?"
                );

                if (!confirmDelete) {
                    return;
                }

                try {
                    deleteButton.disabled = true;
                    deleteButton.textContent = "Deleting...";

                    const deleteResponse = await fetch(
                        `/api/delete-scan/${scan.id}`,
                        {
                            method: "DELETE"
                        }
                    );

                    const result = await deleteResponse.json();

                    if (deleteResponse.ok && result.success) {
                        alert("Scan deleted successfully.");
                        await loadHistory();
                    } else {
                        alert(result.message || "Unable to delete scan.");
                        deleteButton.disabled = false;
                        deleteButton.textContent = "Delete";
                    }

                } catch (error) {
                    alert("Unable to delete scan. Please try again.");

                    deleteButton.disabled = false;
                    deleteButton.textContent = "Delete";
                }

            });

            actionCell.appendChild(deleteButton);
            row.appendChild(actionCell);

            tableBody.appendChild(row);
        });

    } catch (error) {
        tableBody.innerHTML = "";

        const row = document.createElement("tr");
        const cell = document.createElement("td");

        cell.colSpan = 7;
        cell.textContent = error.message;

        row.appendChild(cell);
        tableBody.appendChild(row);
    }
}

document.addEventListener("DOMContentLoaded", loadHistory);
