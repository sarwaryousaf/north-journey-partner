
// Helper to fetch and display data
async function fetchData(url) {
    const response = await fetch(url);
    if (!response.ok) {
        console.error("Failed to fetch", url);
        return null;
    }
    return await response.json();
}

// Helper to check login status
function isLoggedIn() {
    return localStorage.getItem('token') !== null;
}

// Helper to logout
function logout() {
    localStorage.removeItem('token');
    window.location.href = '/static/admin/login.html';
}
