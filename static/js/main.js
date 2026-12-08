// EcoThreads JavaScript Utilities

document.addEventListener('DOMContentLoaded', function () {
    // Sidebar toggle for mobile view
    const sidebarToggleBtn = document.getElementById('sidebarToggleBtn');
    const appSidebar = document.querySelector('.app-sidebar');
    if (sidebarToggleBtn && appSidebar) {
        sidebarToggleBtn.addEventListener('click', function () {
            appSidebar.classList.toggle('show');
        });
    }

    // Auto-dismiss alert notifications after 6 seconds
    const alerts = document.querySelectorAll('.alert-dismissible');
    alerts.forEach(function (alert) {
        setTimeout(function () {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 6000);
    });
});

// Helper function to mark notification as read
function markNotifRead(notifId, el) {
    fetch('/api/notification-read/' + notifId, { method: 'POST' })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                el.closest('.list-group-item').classList.add('opacity-50');
                el.remove();
            }
        });
}

// Chart initialization helper for Admin Analytics & User Dashboard
function initEcoCharts(chartData) {
    if (!chartData) return;

    // 1. Monthly Trend Line Chart
    const trendCtx = document.getElementById('trendChart');
    if (trendCtx) {
        new Chart(trendCtx, {
            type: 'line',
            data: {
                labels: chartData.charts.monthly.labels,
                datasets: [{
                    label: 'Waste Generation (kg)',
                    data: chartData.charts.monthly.data,
                    borderColor: '#2d6a4f',
                    backgroundColor: 'rgba(82, 183, 136, 0.15)',
                    fill: true,
                    tension: 0.35,
                    borderWidth: 3,
                    pointRadius: 4,
                    pointBackgroundColor: '#1b4332'
                }]
            },
            options: {
                responsive: true,
                plugins: { legend: { display: false } },
                scales: {
                    y: { beginAtZero: true, grid: { color: '#f3f4f6' } },
                    x: { grid: { display: false } }
                }
            }
        });
    }

    // 2. Waste Category Bar Chart
    const catCtx = document.getElementById('categoryChart');
    if (catCtx) {
        new Chart(catCtx, {
            type: 'bar',
            data: {
                labels: chartData.charts.categories.labels,
                datasets: [{
                    label: 'Weight (kg)',
                    data: chartData.charts.categories.data,
                    backgroundColor: ['#1b4332', '#2d6a4f', '#40916c', '#52b788', '#74c69d', '#95d5b2'],
                    borderRadius: 8
                }]
            },
            options: {
                responsive: true,
                plugins: { legend: { display: false } },
                scales: {
                    y: { beginAtZero: true, grid: { color: '#f3f4f6' } },
                    x: { grid: { display: false } }
                }
            }
        });
    }

    // 3. Processing Breakdown Doughnut Chart
    const processCtx = document.getElementById('processingChart');
    if (processCtx) {
        new Chart(processCtx, {
            type: 'doughnut',
            data: {
                labels: chartData.charts.processing.labels,
                datasets: [{
                    data: chartData.charts.processing.data,
                    backgroundColor: ['#2d6a4f', '#0284c7', '#d97706', '#94a3b8'],
                    hoverOffset: 4
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: { position: 'bottom' }
                },
                cutout: '70%'
            }
        });
    }

    // 4. Location Bar Chart
    const locCtx = document.getElementById('locationChart');
    if (locCtx) {
        new Chart(locCtx, {
            type: 'bar',
            data: {
                labels: chartData.charts.locations.labels,
                datasets: [{
                    label: 'Waste Volume (kg)',
                    data: chartData.charts.locations.data,
                    backgroundColor: '#40916c',
                    borderRadius: 8
                }]
            },
            options: {
                responsive: true,
                plugins: { legend: { display: false } },
                scales: {
                    y: { beginAtZero: true, grid: { color: '#f3f4f6' } },
                    x: { grid: { display: false } }
                }
            }
        });
    }
}

// Leaflet Map Initialization for Admin & User Map Views
function initEcoMap(mapId) {
    const mapElement = document.getElementById(mapId);
    if (!mapElement) return;

    // Default center set to Tamil Nadu textile hub (Tiruppur / Coimbatore area)
    const map = L.map(mapId).setView([11.0500, 77.1000], 9);

    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
    }).addTo(map);

    // Custom Icon Markers
    const wasteIcon = L.divIcon({
        className: 'custom-map-icon',
        html: '<div style="background-color: #2d6a4f; color: white; width: 32px; height: 32px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 14px; border: 2px solid white; box-shadow: 0 2px 8px rgba(0,0,0,0.3);"><i class="bi bi-box-seam"></i></div>',
        iconSize: [32, 32],
        iconAnchor: [16, 16]
    });

    const recyclerIcon = L.divIcon({
        className: 'custom-map-icon',
        html: '<div style="background-color: #0284c7; color: white; width: 34px; height: 34px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 15px; border: 2px solid white; box-shadow: 0 2px 8px rgba(0,0,0,0.3);"><i class="bi bi-building"></i></div>',
        iconSize: [34, 34],
        iconAnchor: [17, 17]
    });

    // Fetch live map data from API
    fetch('/api/map-locations')
        .then(res => res.json())
        .then(data => {
            // Plot Waste Locations
            if (data.wastes) {
                data.wastes.forEach(w => {
                    L.marker([w.lat, w.lng], { icon: wasteIcon })
                        .addTo(map)
                        .bindPopup(`
                            <div style="font-family: system-ui;">
                                <h6 style="margin:0 0 4px; font-weight:700; color:#1b4332;">${w.id} - ${w.category}</h6>
                                <p style="margin:0; font-size:13px;"><b>Weight:</b> ${w.weight} kg</p>
                                <p style="margin:0; font-size:13px;"><b>Location:</b> ${w.location}</p>
                                <p style="margin:4px 0 0; font-size:12px;"><span class="badge bg-success">${w.status}</span></p>
                            </div>
                        `);
                });
            }

            // Plot Recycler Locations
            if (data.recyclers) {
                data.recyclers.forEach(r => {
                    L.marker([r.lat, r.lng], { icon: recyclerIcon })
                        .addTo(map)
                        .bindPopup(`
                            <div style="font-family: system-ui;">
                                <h6 style="margin:0 0 4px; font-weight:700; color:#0284c7;">${r.name}</h6>
                                <p style="margin:0; font-size:13px;"><b>Type:</b> ${r.org_type}</p>
                                <p style="margin:0; font-size:13px;"><b>Accepts:</b> ${r.accepted}</p>
                                <p style="margin:0; font-size:13px;"><b>City:</b> ${r.location}</p>
                            </div>
                        `);
                });
            }
        });
}
