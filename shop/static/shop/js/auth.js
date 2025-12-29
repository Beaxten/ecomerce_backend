// Authentication Utility Functions
// Simple encryption/decryption for localStorage (basic security)

const AUTH_KEY = 'ecom_user_session';
const ENCRYPTION_OFFSET = 7; // Simple Caesar cipher offset

// Simple encryption function
function encryptData(data) {
    const jsonStr = JSON.stringify(data);
    return btoa(jsonStr); // Base64 encoding
}

// Simple decryption function
function decryptData(encrypted) {
    try {
        const jsonStr = atob(encrypted); // Base64 decoding
        return JSON.parse(jsonStr);
    } catch (e) {
        return null;
    }
}

// Store user session in localStorage
function storeUserSession(userData) {
    const sessionData = {
        user_id: userData.user_id,
        username: userData.username,
        email: userData.email,
        timestamp: new Date().getTime()
    };
    const encrypted = encryptData(sessionData);
    localStorage.setItem(AUTH_KEY, encrypted);
}

// Get user session from localStorage
function getUserSession() {
    const encrypted = localStorage.getItem(AUTH_KEY);
    if (!encrypted) return null;

    const sessionData = decryptData(encrypted);
    if (!sessionData) return null;

    // Check if session is older than 30 days
    const thirtyDays = 30 * 24 * 60 * 60 * 1000;
    if (new Date().getTime() - sessionData.timestamp > thirtyDays) {
        clearUserSession();
        return null;
    }

    return sessionData;
}

// Clear user session
function clearUserSession() {
    localStorage.removeItem(AUTH_KEY);
}

// Check if user is authenticated
function isAuthenticated() {
    const session = getUserSession();
    return session !== null;
}

// Require authentication (redirect to login if not authenticated)
function requireAuth(redirectUrl = '/shop/login/') {
    if (!isAuthenticated()) {
        window.location.href = redirectUrl;
        return false;
    }
    return true;
}

// Get current user ID
function getCurrentUserId() {
    const session = getUserSession();
    return session ? session.user_id : null;
}

// Get current username
function getCurrentUsername() {
    const session = getUserSession();
    return session ? session.username : null;
}

// Logout function
function logout() {
    clearUserSession();
    window.location.href = '/shop/';
}
