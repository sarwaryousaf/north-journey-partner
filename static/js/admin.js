
// Check authentication on load
if (!localStorage.getItem('token')) {
    window.location.href = '/static/admin/login.html';
}

const token = localStorage.getItem('token');
const contentDiv = document.getElementById('main-content');
const menuLinks = document.querySelectorAll('.sidebar-menu a');

// Cache for storing tour and destination data to avoid JSON.stringify issues
const dataCache = {
    tours: [],
    destinations: []
};

function setActiveLink(sectionId) {
    menuLinks.forEach(link => {
        link.classList.remove('active');
        if (link.getAttribute('href') === `#${sectionId}`) {
            link.classList.add('active');
        }
    });
}

async function fetchAdminData(url, method = 'GET', body = null) {
    const options = {
        method,
        headers: {
            'Authorization': `Bearer ${token}`
        }
    };
    if (body) {
        options.headers['Content-Type'] = 'application/json';
        options.body = JSON.stringify(body);
    }
    try {
        const response = await fetch(url, options);
        if (response.status === 401) {
            logout();
            return null;
        }
        if (!response.ok) {
            const err = await response.json();
            console.error("Admin API Error:", err);
            alert("Error: " + (err.detail || "Request failed"));
            return null;
        }
        return await response.json();
    } catch (e) {
        console.error("Fetch error:", e);
        return null;
    }
}

async function showSection(section) {
    setActiveLink(section);
    contentDiv.innerHTML = '<p>Loading...</p>';

    switch (section) {
        case 'dashboard':
            await renderDashboard();
            break;
        case 'destinations':
            await renderDestinations();
            break;
        case 'tours':
            await renderTours();
            break;
        case 'bookings':
            await renderBookings();
            break;
        case 'kb':
            await renderKB();
            break;
        case 'gallery':
            await renderGallery();
            break;
        case 'chat-logs':
            await renderChatLogs();
            break;
        case 'maintenance':
            renderMaintenance();
            break;
    }
}

async function renderDashboard(period = 'day') {
    const stats = await fetchAdminData(`/api/admin/stats?period=${period}`);
    if (!stats) return;

    contentDiv.innerHTML = `
        <h1>Dashboard Overview</h1>
        <div class="stats-grid">
            <div class="stat-card">
                <h3>${stats.total_bookings}</h3>
                <p>Total Bookings</p>
            </div>
            <div class="stat-card">
                <h3>${stats.total_visitors}</h3>
                <p>Total Visitors</p>
            </div>
        </div>

        <div style="display: grid; grid-template-columns: 1fr; gap: 2rem; margin-bottom: 2rem;">
            <!-- Visitor Trends Bar Chart -->
            <div style="background: white; padding: 2rem; border-radius: 12px; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1);">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1.5rem;">
                    <h3>Visitor Trends</h3>
                    <div style="display: flex; gap: 5px;">
                        <button class="action-btn" style="background: ${period === 'day' ? '#3498db' : '#bdc3c7'}" onclick="renderDashboard('day')">Daily</button>
                        <button class="action-btn" style="background: ${period === 'week' ? '#3498db' : '#bdc3c7'}" onclick="renderDashboard('week')">Weekly</button>
                        <button class="action-btn" style="background: ${period === 'month' ? '#3498db' : '#bdc3c7'}" onclick="renderDashboard('month')">Monthly</button>
                    </div>
                </div>
                <div style="height: 300px; position: relative;">
                    <canvas id="visitorChart"></canvas>
                </div>
            </div>

            <!-- Pie Charts Row -->
            <div style="background: white; padding: 2rem; border-radius: 12px; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1);">
                <h3 style="margin-bottom: 1.5rem;">Visitors by Page</h3>
                <div style="height: 300px; position: relative;">
                    <canvas id="visitorPieChart"></canvas>
                </div>
            </div>
        </div>

        <div style="background: white; padding: 2rem; border-radius: 12px; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1);">
            <h3>Quick Actions</h3>
            <div style="display: flex; gap: 10px; flex-wrap: wrap; margin-top: 15px;">
                <button class="btn" onclick="showSection('gallery')">📸 Upload to Gallery</button>
                <button class="btn" onclick="showSection('tours')" style="background: #8e44ad">🎒 Manage Tours</button>
                <button class="btn" onclick="showSection('destinations')" style="background: #d35400">📍 Manage Destinations</button>
                <button class="btn" onclick="showSection('bookings')" style="background: #27ae60">📅 View Bookings</button>
            </div>
        </div>
    `;

    // 1. Visitor Trends Bar Chart
    const ctxBar = document.getElementById('visitorChart').getContext('2d');
    new Chart(ctxBar, {
        type: 'bar',
        data: {
            labels: stats.visitor_trends.map(t => t.date),
            datasets: [{
                label: `Visitors (${period === 'day' ? 'Daily' : period === 'week' ? 'Weekly' : 'Monthly'})`,
                data: stats.visitor_trends.map(t => t.count),
                backgroundColor: '#3498db',
                borderRadius: 4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: { y: { beginAtZero: true, ticks: { stepSize: 1 } } }
        }
    });

    // 2. Visitors by Page Doughnut Chart (More modern than Pie)
    const ctxPie2 = document.getElementById('visitorPieChart').getContext('2d');
    new Chart(ctxPie2, {
        type: 'doughnut',
        data: {
            labels: stats.visitors_by_page.map(p => {
                const page = p.page || '/';
                if (page === '/') return '🏠 Home';
                if (page.includes('booking')) return '📅 Booking';
                if (page.includes('destinations')) return '📍 Destinations';
                if (page.includes('tours')) return '🎒 Tours';
                if (page.includes('gallery')) return '📸 Gallery';
                if (page.includes('contact')) return '📞 Contact';
                if (page.includes('about')) return 'ℹ️ About';
                return page.replace('.html', '').replace('/', '').toUpperCase();
            }),
            datasets: [{
                data: stats.visitors_by_page.map(p => p.count),
                backgroundColor: [
                    '#3498db', // Blue
                    '#2ecc71', // Green
                    '#f1c40f', // Yellow
                    '#e67e22', // Orange
                    '#e74c3c', // Red
                    '#9b59b6', // Purple
                    '#34495e'  // Dark Blue
                ],
                borderWidth: 2,
                hoverOffset: 15
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            cutout: '60%',
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        padding: 20,
                        usePointStyle: true,
                        font: { size: 12, weight: 'bold' }
                    }
                }
            }
        }
    });
}

async function renderBookings() {
    const bookings = await fetchAdminData('/api/bookings/');
    const tours = await fetchAdminData('/api/public/tours');
    if (!bookings || !tours) return;

    let html = `
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1.5rem;">
            <h1>Manage Bookings</h1>
            <button class="btn" onclick="toggleManualBookingForm()" id="toggle-booking-btn">➕ Add Manual Booking</button>
        </div>

        <!-- Manual Booking Form -->
        <div id="manual-booking-container" style="display: none; background: white; padding: 25px; border-radius: 12px; margin-bottom: 25px; box-shadow: 0 4px 15px rgba(0,0,0,0.05); border: 1px solid #e2e8f0;">
            <h3 style="margin-top: 0; margin-bottom: 20px; color: #1e293b;">New Manual Booking</h3>
            <form id="manual-booking-form" onsubmit="event.preventDefault(); submitManualBooking();">
                <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px;">
                    <div class="form-group">
                        <label>Customer Name</label>
                        <input type="text" id="mb-name" placeholder="Full Name" required>
                    </div>
                    <div class="form-group">
                        <label>Email Address</label>
                        <input type="email" id="mb-email" placeholder="email@example.com" required>
                    </div>
                    <div class="form-group">
                        <label>Phone Number</label>
                        <input type="tel" id="mb-phone" placeholder="+92 ..." required>
                    </div>
                    <div class="form-group">
                        <label>Select Tour Package</label>
                        <select id="mb-tour" required>
                            <option value="">Choose a tour...</option>
                            ${tours.map(t => `<option value="${t.id}">${t.title} (${t.duration}) - $${t.price}</option>`).join('')}
                        </select>
                    </div>
                    <div class="form-group">
                        <label>Travel Date</label>
                        <input type="date" id="mb-date" required>
                    </div>
                    <div class="form-group">
                        <label>No. of Travelers</label>
                        <input type="number" id="mb-count" value="1" min="1" required>
                    </div>
                    <div class="form-group">
                        <label>Total Price (PKR)</label>
                        <input type="text" id="mb-price-pkr" placeholder="e.g. 150,000" required>
                    </div>
                </div>
                <div style="margin-top: 25px; display: flex; gap: 10px;">
                    <button type="submit" class="btn" style="background: #3498db;">Create Booking</button>
                    <button type="button" class="btn" style="background: #64748b;" onclick="toggleManualBookingForm()">Cancel</button>
                </div>
            </form>
        </div>

        <table class="data-table">
            <thead>
                <tr>
                    <th>ID</th>
                    <th>User Details</th>
                    <th>Tour</th>
                    <th>Date / Status</th>
                    <th>Actions</th>
                </tr>
            </thead>
            <tbody>
    `;

    bookings.forEach(b => {
        const statusColor = b.status === 'confirmed' ? '#2ecc71' : (b.status === 'cancelled' ? '#e74c3c' : '#f1c40f');
        const tourTitle = b.tour ? b.tour.title : `Tour ID: ${b.tour_id}`;

        html += `
            <tr>
                <td>${b.id}</td>
                <td>
                    <strong>${b.user_name}</strong><br>
                    <small style="color: #666;">${b.user_email}</small><br>
                    <small style="color: #666;">${b.user_phone}</small>
                </td>
                <td>${tourTitle}</td>
                <td>
                    ${new Date(b.travel_date).toLocaleDateString()}<br>
                    <span style="background: ${statusColor}; color: white; padding: 2px 8px; border-radius: 10px; font-size: 0.8rem; text-transform: capitalize;">
                        ${b.status}
                    </span>
                </td>
                <td>
                    <div style="display: flex; gap: 5px; flex-wrap: wrap;">
                        ${b.status === 'pending' ? `<button class="action-btn" style="background:#2ecc71; padding: 4px 8px;" onclick="updateBookingStatus(${b.id}, 'confirmed')">Confirm</button>` : ''}
                        ${b.status !== 'cancelled' ? `<button class="action-btn" style="padding: 4px 8px;" onclick="updateBookingStatus(${b.id}, 'cancelled')">Cancel</button>` : ''}
                        <button class="action-btn" style="background: #9b59b6; padding: 4px 8px;" onclick="generateVoucher(${b.id})">🎫 Voucher</button>
                    </div>
                </td>
            </tr>
        `;
    });

    html += '</tbody></table>';
    contentDiv.innerHTML = html;
}

async function generateVoucher(bookingId) {
    const bookings = await fetchAdminData('/api/bookings/');
    const booking = bookings.find(b => b.id === bookingId);
    if (!booking) return alert('Booking not found');

    const tour = booking.tour;
    const pricePkr = localStorage.getItem(`price_pkr_${booking.id}`) || 'N/A';

    const voucherHtml = `
        <!DOCTYPE html>
        <html>
        <head>
            <title>Booking Voucher - #${booking.id}</title>
            <style>
                body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; padding: 40px; color: #333; background: #f8fafc; }
                .edit-tip { background: #3498db; color: white; padding: 10px; text-align: center; border-radius: 5px; margin-bottom: 20px; font-size: 14px; }
                .voucher-container { max-width: 800px; margin: auto; border: 2px solid #2c3e50; padding: 30px; border-radius: 10px; position: relative; background: white; }
                .header { text-align: center; border-bottom: 2px solid #3498db; padding-bottom: 20px; margin-bottom: 30px; }
                .logo { font-size: 24px; font-weight: bold; color: #2c3e50; text-transform: uppercase; letter-spacing: 2px; }
                .title { font-size: 18px; color: #3498db; margin-top: 5px; }
                .section { margin-bottom: 25px; display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }
                .section-title { font-weight: bold; color: #2c3e50; border-bottom: 1px solid #eee; padding-bottom: 5px; margin-bottom: 10px; grid-column: span 2; }
                .info-item { margin-bottom: 10px; }
                .label { font-size: 12px; color: #7f8c8d; text-transform: uppercase; display: block; }
                .value { font-size: 16px; font-weight: 500; outline: none; }
                .status-badge { position: absolute; top: 30px; right: 30px; padding: 5px 15px; border-radius: 20px; color: white; text-transform: uppercase; font-size: 12px; font-weight: bold; }
                .footer { text-align: center; margin-top: 40px; font-size: 12px; color: #95a5a6; border-top: 1px dashed #ccc; padding-top: 20px; }
                @media print { .print-btn, .edit-tip { display: none; } body { padding: 0; background: white; } .voucher-container { border: none; } }
                .print-btn { background: #2ecc71; color: white; border: none; padding: 12px 25px; border-radius: 5px; cursor: pointer; display: block; margin: 20px auto; font-weight: bold; font-size: 16px; transition: 0.3s; }
                .print-btn:hover { background: #27ae60; }
                [contenteditable="true"]:hover { background: #fff9c4; border-radius: 3px; }
            </style>
        </head>
        <body>
            <div class="edit-tip">💡 <strong>Quick Tip:</strong> You can click anywhere on the text below to edit details manually before printing!</div>
            
            <div class="voucher-container" contenteditable="true">
                <div class="status-badge" style="background: ${booking.status === 'confirmed' ? '#2ecc71' : '#f1c40f'}">
                    ${booking.status}
                </div>
                <div class="header">
                    <div class="logo">North Journey Partner</div>
                    <div class="title">Official Travel Voucher</div>
                </div>

                <div class="section">
                    <div class="section-title">Booking Details</div>
                    <div class="info-item"><span class="label">Voucher ID</span><span class="value">#NJP-${booking.id}</span></div>
                    <div class="info-item"><span class="label">Date Issued</span><span class="value">${new Date().toLocaleDateString()}</span></div>
                </div>

                <div class="section">
                    <div class="section-title">Traveler Information</div>
                    <div class="info-item"><span class="label">Main Traveler</span><span class="value">${booking.user_name}</span></div>
                    <div class="info-item"><span class="label">Contact Email</span><span class="value">${booking.user_email}</span></div>
                    <div class="info-item"><span class="label">Phone Number</span><span class="value">${booking.user_phone}</span></div>
                    <div class="info-item"><span class="label">Total Travelers</span><span class="value">${booking.travelers} Person(s)</span></div>
                </div>

                <div class="section">
                    <div class="section-title">Itinerary Details</div>
                    <div class="info-item" style="grid-column: span 2;"><span class="label">Tour Package</span><span class="value">${tour ? tour.title : 'Custom Package'}</span></div>
                    <div class="info-item"><span class="label">Departure Date</span><span class="value">${new Date(booking.travel_date).toLocaleDateString()}</span></div>
                    <div class="info-item"><span class="label">Duration</span><span class="value">${tour ? tour.duration : 'N/A'}</span></div>
                    <div class="info-item"><span class="label">Total Price (PKR)</span><span class="value" style="color: #e67e22; font-size: 1.2rem; font-weight: bold;">Rs. ${pricePkr}</span></div>
                </div>

                <div class="footer">
                    <p>Thank you for choosing North Journey Partner! Please bring a printed or digital copy of this voucher.</p>
                    <p>Support: support@njp.com | +92 300 1234567 | www.njp.com</p>
                </div>
            </div>
            <button class="print-btn" onclick="window.print()">🖨️ Print Final Voucher</button>
        </body>
        </html>
    `;

    const printWindow = window.open('', '_blank');
    printWindow.document.write(voucherHtml);
    printWindow.document.close();
}

function toggleManualBookingForm() {
    const container = document.getElementById('manual-booking-container');
    const btn = document.getElementById('toggle-booking-btn');
    if (container.style.display === 'none') {
        container.style.display = 'block';
        btn.textContent = '✖ Close Form';
        btn.style.background = '#e74c3c';
    } else {
        container.style.display = 'none';
        btn.textContent = '➕ Add Manual Booking';
        btn.style.background = ''; // Use default btn color
    }
}

async function submitManualBooking() {
    const tourId = parseInt(document.getElementById('mb-tour').value);
    const travelers = parseInt(document.getElementById('mb-count').value);
    const travelDate = document.getElementById('mb-date').value;
    const pricePkr = document.getElementById('mb-price-pkr').value;

    if (isNaN(tourId)) return alert('Please select a valid tour package.');
    if (!travelDate) return alert('Please select a travel date.');

    const data = {
        user_name: document.getElementById('mb-name').value,
        user_email: document.getElementById('mb-email').value,
        user_phone: document.getElementById('mb-phone').value,
        tour_id: tourId,
        travel_date: travelDate,
        travelers: travelers
    };

    // Note: We'll store the PKR price in the custom_price property if needed 
    // or just pass it to the voucher generation via a local cache/state if the DB won't store it.
    // For now, let's just make sure the booking is created.

    const result = await fetchAdminData('/api/bookings/', 'POST', data);
    if (result) {
        // Store the PKR price in local cache associated with this booking ID if successful
        localStorage.setItem(`price_pkr_${result.id}`, pricePkr);
        alert('Manual booking created successfully!');
        renderBookings();
    }
}

async function updateBookingStatus(id, status) {
    if (!confirm(`Are you sure you want to mark this booking as ${status}?`)) return;

    const result = await fetchAdminData(`/api/bookings/${id}/status?status=${status}`, 'PUT');
    if (result) {
        if (status === 'confirmed') {
            alert('Booking confirmed! Customer has been notified 📧 ✅');
        }
        renderBookings();
    }
}
async function renderDestinations() {
    const destinations = await fetchAdminData('/api/public/destinations');
    dataCache.destinations = destinations; // Store in cache

    let html = `
        <h1>Manage Destinations</h1>
        <div style="background: white; padding: 20px; border-radius: 8px; margin-bottom: 20px; box-shadow: 0 2px 5px rgba(0,0,0,0.05);">
            <h3>Add / Edit Destination</h3>
            <form id="destination-form" onsubmit="event.preventDefault(); saveDestination();">
                <input type="hidden" id="dest-id">
                <div class="grid" style="grid-template-columns: repeat(2, 1fr); gap: 15px;">
                    <div class="form-group">
                        <label>Destination Name</label>
                        <input type="text" id="dest-name" required>
                    </div>
                    <div class="form-group">
                        <label>Best Season</label>
                        <input type="text" id="dest-season" placeholder="e.g. May to October" required>
                    </div>
                    <div class="form-group" style="grid-column: span 2;">
                        <label>Description</label>
                        <textarea id="dest-desc" required style="width: 100%; height: 80px;"></textarea>
                    </div>
                    <div class="form-group" style="grid-column: span 2;">
                        <label>Image URL</label>
                        <input type="text" id="dest-image" placeholder="https://..." value="https://placehold.co/800x600">
                    </div>
                </div>
                <button type="submit" class="btn" id="dest-submit-btn">Create Destination</button>
                <button type="button" class="btn" style="background:#7f8c8d; display:none;" id="dest-cancel-btn" onclick="resetDestForm()">Cancel</button>
            </form>
        </div>

        <table class="data-table">
            <thead>
                <tr>
                    <th>Name</th>
                    <th>Best Season</th>
                    <th>Actions</th>
                </tr>
            </thead>
            <tbody>
    `;

    destinations.forEach((d, index) => {
        html += `
            <tr>
                <td>${d.name}</td>
                <td>${d.best_season}</td>
                <td>
                     <button class="action-btn" style="background:#3498db" onclick="editDestinationByIndex(${index})">Edit</button>
                     <button class="action-btn" onclick="deleteDestination(${d.id})">Delete</button>
                </td>
            </tr>
        `;
    });

    html += '</tbody></table>';
    contentDiv.innerHTML = html;
}

async function saveDestination() {
    const id = document.getElementById('dest-id').value;
    const data = {
        name: document.getElementById('dest-name').value,
        best_season: document.getElementById('dest-season').value,
        description: document.getElementById('dest-desc').value,
        images: document.getElementById('dest-image').value
    };

    let res;
    // Check if ID exists and is not "undefined" string - if so, UPDATE, otherwise CREATE
    if (id && id !== 'undefined' && id.trim() !== '') {
        res = await fetchAdminData(`/api/admin/destinations/${id}`, 'PUT', data);
    } else {
        res = await fetchAdminData('/api/admin/destinations', 'POST', data);
    }

    if (res) {
        alert(id && id !== 'undefined' && id.trim() !== '' ? "Destination updated successfully!" : "Destination created successfully!");
        renderDestinations();
    }
}

function editDestination(d) {
    document.getElementById('dest-id').value = d.id;
    document.getElementById('dest-name').value = d.name;
    document.getElementById('dest-season').value = d.best_season;
    document.getElementById('dest-desc').value = d.description;
    document.getElementById('dest-image').value = d.images;

    document.getElementById('dest-submit-btn').textContent = "Update Destination";
    document.getElementById('dest-cancel-btn').style.display = "inline-block";
    window.scrollTo(0, 0);
}

function editDestinationByIndex(index) {
    const d = dataCache.destinations[index];
    if (d) editDestination(d);
}

function resetDestForm() {
    document.getElementById('destination-form').reset();
    document.getElementById('dest-id').value = "";
    document.getElementById('dest-submit-btn').textContent = "Create Destination";
    document.getElementById('dest-cancel-btn').style.display = "none";
}

async function deleteDestination(id) {
    if (!confirm("Delete this destination? All associated tours will be affected!")) return;
    await fetchAdminData(`/api/admin/destinations/${id}`, 'DELETE');
    renderDestinations();
}


// --- Tours Logic ---
async function renderTours() {
    const tours = await fetchAdminData('/api/public/tours');
    const destinations = await fetchAdminData('/api/public/destinations');
    dataCache.tours = tours; // Store in cache

    let html = `
        <h1>Manage Tours</h1>
        <div style="background: white; padding: 20px; border-radius: 8px; margin-bottom: 20px; box-shadow: 0 2px 5px rgba(0,0,0,0.05);">
            <h3>Add / Edit Tour Package</h3>
            <form id="tour-form" onsubmit="event.preventDefault(); saveTour();">
                <input type="hidden" id="tour-id">
                <div class="grid" style="grid-template-columns: repeat(2, 1fr); gap: 15px;">
                    <div class="form-group">
                        <label>Tour Title</label>
                        <input type="text" id="tour-title" required>
                    </div>
                    <div class="form-group">
                        <label>Destination</label>
                        <select id="tour-destination" required>
                            <option value="">Select Destination</option>
                            ${destinations.map(d => `<option value="${d.id}">${d.name}</option>`).join('')}
                        </select>
                    </div>
                    <div class="form-group">
                        <label>Price (PKR)</label>
                        <input type="number" id="tour-price" required>
                    </div>
                    <div class="form-group">
                        <label>Duration</label>
                        <input type="text" id="tour-duration" placeholder="e.g. 5 Days" required>
                    </div>
                    <div class="form-group">
                        <label>Package Type</label>
                        <select id="tour-type" required>
                            <option value="budget">Budget</option>
                            <option value="standard">Standard</option>
                            <option value="luxury">Luxury</option>
                            <option value="cultural">Cultural</option>
                            <option value="adventure">Adventure</option>
                        </select>
                    </div>
                    <div class="form-group">
                        <label>Description</label>
                        <textarea id="tour-desc" required style="width: 100%; height: 60px;"></textarea>
                    </div>
                </div>
                <button type="submit" class="btn" id="tour-submit-btn">Create Tour Package</button>
                <button type="button" class="btn" style="background:#7f8c8d; display:none;" id="tour-cancel-btn" onclick="resetTourForm()">Cancel</button>
            </form>
        </div>

        <table class="data-table">
            <thead>
                <tr>
                    <th>Title</th>
                    <th>Destination</th>
                    <th>Price</th>
                    <th>Duration</th>
                    <th>Type</th>
                    <th>Actions</th>
                </tr>
            </thead>
            <tbody>
    `;
    tours.forEach((t, index) => {
        html += `
            <tr>
                <td>${t.title}</td>
                <td>${t.destination ? t.destination.name : '<em>No Destination</em>'}</td>
                <td>Rs. ${t.price.toLocaleString()}</td>
                <td>${t.duration}</td>
                <td><span style="text-transform: capitalize;">${t.package_type}</span></td>
                <td>
                    <button class="action-btn" style="background:#3498db" onclick="editTourByIndex(${index})">Edit</button>
                    <button class="action-btn" onclick="deleteTour(${t.id})">Delete</button>
                </td>
            </tr>
        `;
    });
    html += '</tbody></table>';
    contentDiv.innerHTML = html;
}

async function saveTour() {
    const id = document.getElementById('tour-id').value;
    const data = {
        title: document.getElementById('tour-title').value,
        destination_id: parseInt(document.getElementById('tour-destination').value),
        price: parseFloat(document.getElementById('tour-price').value),
        duration: document.getElementById('tour-duration').value,
        package_type: document.getElementById('tour-type').value,
        description: document.getElementById('tour-desc').value
    };

    let res;
    // Check if ID exists and is not "undefined" string - if so, UPDATE, otherwise CREATE
    if (id && id !== 'undefined' && id.trim() !== '') {
        res = await fetchAdminData(`/api/admin/tours/${id}`, 'PUT', data);
    } else {
        res = await fetchAdminData('/api/admin/tours', 'POST', data);
    }

    if (res) {
        alert(id && id !== 'undefined' && id.trim() !== '' ? "Tour updated successfully!" : "Tour package created successfully!");
        renderTours();
    }
}

function editTour(t) {
    console.log('Editing tour:', t); // Debug log

    document.getElementById('tour-id').value = t.id;
    document.getElementById('tour-title').value = t.title;
    // Handle both nested (destination.id) and flat (destination_id) structures
    document.getElementById('tour-destination').value = t.destination_id || (t.destination ? t.destination.id : '');
    document.getElementById('tour-price').value = t.price;
    document.getElementById('tour-duration').value = t.duration;
    document.getElementById('tour-type').value = t.package_type;
    document.getElementById('tour-desc').value = t.description;

    document.getElementById('tour-submit-btn').textContent = "Update Tour Package";
    document.getElementById('tour-cancel-btn').style.display = "inline-block";
    window.scrollTo(0, 0);
}

function editTourByIndex(index) {
    const t = dataCache.tours[index];
    if (t) editTour(t);
}

function resetTourForm() {
    document.getElementById('tour-form').reset();
    document.getElementById('tour-id').value = "";
    document.getElementById('tour-submit-btn').textContent = "Create Tour Package";
    document.getElementById('tour-cancel-btn').style.display = "none";
}

async function deleteTour(id) {
    if (!confirm("Are you sure you want to delete this tour?")) return;
    await fetchAdminData(`/api/admin/tours/${id}`, 'DELETE');
    renderTours();
}

// --- Knowledge Base Logic ---
async function renderKB() {
    const kbs = await fetchAdminData('/api/chatbot/kb');
    let html = `
        <h1>Knowledge Base</h1>
        <button class="btn" style="margin-bottom: 20px;" onclick="promptCreateKB()">+ Add Entry</button>
        <table class="data-table">
            <thead>
                <tr>
                    <th>Category</th>
                    <th>Keywords</th>
                    <th>Question</th>
                    <th>Active</th>
                </tr>
            </thead>
            <tbody>
    `;
    kbs.forEach(k => {
        html += `
            <tr>
                <td>${k.category}</td>
                <td>${k.keywords}</td>
                <td>${k.question}</td>
                <td>${k.is_active}</td>
            </tr>
        `;
    });
    html += '</tbody></table>';
    contentDiv.innerHTML = html;
}

async function promptCreateKB() {
    // In a real app this would be a modal form
    const category = prompt("Category:");
    const keywords = prompt("Keywords (comma separated):");
    const question = prompt("Question:");
    const answer = prompt("Answer:");

    if (category && keywords && question && answer) {
        await fetchAdminData('/api/chatbot/kb', 'POST', {
            category, keywords, question, answer, is_active: true
        });
        renderKB();
    }
}

// --- Gallery Logic ---
async function renderGallery() {
    const images = await fetchAdminData('/api/public/gallery');
    let html = `
        <h1>Manage Gallery</h1>
        <div style="background: white; padding: 20px; border-radius: 8px; margin-bottom: 20px; box-shadow: 0 2px 5px rgba(0,0,0,0.05);">
            <h3>Upload New Image</h3>
            <form id="upload-form" onsubmit="event.preventDefault(); uploadImage();">
                <div class="form-group">
                    <label>Title</label>
                    <input type="text" id="img-title" required style="width: 100%; margin-bottom: 10px; padding: 5px;">
                </div>
                <div class="form-group">
                    <label>Caption</label>
                    <input type="text" id="img-caption" required style="width: 100%; margin-bottom: 10px; padding: 5px;">
                </div>
                <div class="form-group">
                    <label>Image File</label>
                    <input type="file" id="img-file" accept="image/*" required style="width: 100%; margin-bottom: 10px;">
                </div>
                <button type="submit" class="btn">Upload</button>
            </form>
        </div>
        
        <div class="grid">
    `;

    if (images && images.length > 0) {
        images.forEach(img => {
            html += `
                <div class="card">
                    <img src="${img.image_url}" alt="${img.title}" style="height: 200px; object-fit: cover;">
                    <div class="card-content">
                        <h4 style="margin:0;">${img.title}</h4>
                        <p style="margin:5px 0 10px; color:#777;">${img.caption}</p>
                        <button class="action-btn" onclick="deleteImage(${img.id})">Delete</button>
                    </div>
                </div>
            `;
        });
    } else {
        html += '<p>No images in gallery.</p>';
    }

    html += '</div>';
    contentDiv.innerHTML = html;
}

async function uploadImage() {
    const title = document.getElementById('img-title').value;
    const caption = document.getElementById('img-caption').value;
    const fileInput = document.getElementById('img-file');

    if (fileInput.files.length === 0) return;

    const formData = new FormData();
    formData.append('title', title);
    formData.append('caption', caption);
    formData.append('file', fileInput.files[0]);

    // Custom fetch for multipart/form-data
    try {
        const response = await fetch('/api/admin/gallery/upload', {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${token}`
            },
            body: formData
        });

        if (response.ok) {
            alert("Image uploaded successfully!");
            renderGallery();
        } else {
            alert("Failed to upload image.");
        }
    } catch (e) {
        console.error(e);
        alert("Error uploading image");
    }
}

async function renderChatLogs() {
    const logs = await fetchAdminData('/api/admin/chat-logs');
    if (!logs) return;

    let html = `
        <h1>Chat Logs</h1>
        <table class="data-table">
            <thead>
                <tr>
                    <th>Session ID</th>
                    <th>Sender</th>
                    <th>Message</th>
                    <th>Time</th>
                </tr>
            </thead>
            <tbody>
    `;

    logs.forEach(log => {
        html += `
            <tr>
                <td>${log.session_id}</td>
                <td><span style="color: ${log.sender === 'user' ? '#3498db' : '#2ecc71'}">${log.sender}</span></td>
                <td>${log.message}</td>
                <td>${new Date(log.timestamp).toLocaleString()}</td>
            </tr>
        `;
    });

    html += '</tbody></table>';
    contentDiv.innerHTML = html;
}

async function deleteImage(id) {
    if (!confirm("Delete this image?")) return;
    await fetchAdminData(`/api/admin/gallery/${id}`, 'DELETE');
    renderGallery();
}
async function renderMaintenance() {
    contentDiv.innerHTML = `
        <h1>System Maintenance</h1>
        <p style="margin-bottom: 2rem; color: #666;">Use these tools to re-initialize your site data. Note: Seeding data will add new records to ensure the site is fully populated.</p>
        
        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px;">
            <div style="background: white; padding: 25px; border-radius: 12px; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1); border-left: 5px solid #3498db;">
                <h3 style="margin-top: 0;">📦 Seed Packages</h3>
                <p>Add the <strong>Standard</strong>, <strong>Deluxe</strong>, and <strong>Executive</strong> packages to your tours.</p>
                <button class="btn" onclick="runMaintenance('/api/admin/maintenance/seed-packages')">Run Seed Packages</button>
            </div>

            <div style="background: white; padding: 25px; border-radius: 12px; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1); border-left: 5px solid #27ae60;">
                <h3 style="margin-top: 0;">📍 Seed General Data</h3>
                <p>Populate your site with default Destinations and example Tour descriptions.</p>
                <button class="btn" onclick="runMaintenance('/api/admin/maintenance/seed-data')" style="background: #27ae60;">Run Seed Data</button>
            </div>

            <div style="background: white; padding: 25px; border-radius: 12px; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1); border-left: 5px solid #f1c40f;">
                <h3 style="margin-top: 0;">📊 Simulate Analytics</h3>
                <p>Generate 30 days of random visitor data to test your dashboard charts.</p>
                <button class="btn" onclick="runMaintenance('/api/admin/maintenance/seed-analytics')" style="background: #f1c40f; color: #2c3e50;">Run Analytics Seed</button>
            </div>

            <div style="background: white; padding: 25px; border-radius: 12px; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1); border-left: 5px solid #9b59b6;">
                <h3 style="margin-top: 0;">🤖 Seed Chatbot KB</h3>
                <p>Load chatbot knowledge base from <strong>chatbot_kb.json</strong> with FAQ entries and responses.</p>
                <button class="btn" onclick="runMaintenance('/api/admin/maintenance/seed-chatbot')" style="background: #9b59b6;">Seed Chatbot Data</button>
            </div>
        </div>
    `;
}

async function runMaintenance(endpoint) {
    if (!confirm("Are you sure you want to run this maintenance task?")) return;

    // Show a loading alert or spinner if possible, but alert is simplest
    const res = await fetchAdminData(endpoint, 'POST');
    if (res) {
        alert(res.message || "Task completed successfully!");
    }
}

// Initial Load
showSection('dashboard');
