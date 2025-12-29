document.addEventListener('DOMContentLoaded', async () => {
    await Promise.all([
        loadWebsiteSettings(),
        loadCategories(),
        loadProducts() // This will initial load all products
    ]);
});

let globalProducts = [];
let currentCategory = 'All';

// --- API Functions ---

async function loadWebsiteSettings() {
    try {
        const response = await fetch('/shop/website-settings/');
        const data = await response.json();

        if (data) {
            // Hero
            document.querySelector('#page-title').textContent = data.website_title;

            // Update navigation logo
            document.querySelector('#nav-logo').textContent = data.website_title;

            // Update hero title
            document.querySelector('#hero-title').textContent = data.website_title;



            if (data.about) document.querySelector('#hero-desc').textContent = data.about; // Using 'about' as tagline/desc
            if (data.background_image) {
                document.querySelector('.hero').style.backgroundImage = `url(${data.background_image})`; // ImageField serializes to full URL or path? usually path.
                // If it's just path, we might need /media/ prefix depending on serializer.
                // Serializer uses __all__. ImageField usually returns full URL if request context is passed, or partial path.
                // Let's assume path and check. If it doesn't work, we'll fix.
                // Usually DRF ModelSerializer returns full URL if request is in context.
            }

            // Contact / Footer
            if (data.email) {
                document.querySelectorAll('.store-email').forEach(el => {
                    el.textContent = data.email;
                    el.href = `mailto:${data.email}`;
                });
            }
            if (data.phone) {
                document.querySelectorAll('.store-phone').forEach(el => {
                    el.textContent = data.phone;
                    el.href = `tel:${data.phone}`;
                });
            }
            if (data.map_location) {
                // Assuming map_location is a URL or embed code. User said "Google Maps link or embedded iframe"
                // If it's a link:
                const mapLink = document.querySelector('#map-link');
                if (mapLink) mapLink.href = data.map_location;
            }
        }
    } catch (error) {
        console.error('Error loading settings:', error);
    }
}

async function loadCategories() {
    const container = document.querySelector('#category-row');
    if (!container) return;

    try {
        const response = await fetch('/shop/api/categories-list/'); // Uses our new API
        const categories = await response.json();

        // Clear existing (except "All" if hardcoded, but better to clear and rebuild)
        container.innerHTML = '';

        // Add "All" Category
        const allCard = createCategoryCard({ category: 'All', image: '' }, true);
        container.appendChild(allCard);

        categories.forEach(cat => {
            // Adapter for new API or old API if used.
            // New API returns list of objects.
            // Check structure: serializer fields = ['id', 'category', 'image']
            // cat.category is the name.
            if (cat.category) {
                const card = createCategoryCard(cat);
                container.appendChild(card);
            }
        });

    } catch (error) {
        console.error('Error loading categories:', error);
        container.innerHTML = '<p>Failed to load categories</p>';
    }
}

async function loadProducts() {
    const container = document.querySelector('#products-grid');
    if (!container) return;

    container.innerHTML = '<div class="loading">Loading products...</div>';

    try {
        const response = await fetch('/shop/all-products/');
        const groupedData = await response.json();

        // Flatten data
        globalProducts = [];
        // groupedData is { "CatName": [ {product...}, ... ] }
        Object.keys(groupedData).forEach(catName => {
            const prods = groupedData[catName];
            // Add category name to product object for filtering if needed
            prods.forEach(p => {
                p.categoryName = catName;
                globalProducts.push(p);
            });
        });

        renderProducts(globalProducts);

    } catch (error) {
        console.error('Error loading products:', error);
        container.innerHTML = '<p>Error loading products</p>';
    }
}

// --- Rendering Functions ---

function createCategoryCard(cat, isAll = false) {
    const div = document.createElement('div');
    div.className = 'category-card';
    div.onclick = () => filterByCategory(cat.category || 'All');

    // Image
    const img = document.createElement('img');
    img.className = 'category-img';
    if (isAll) {
        img.src = '/static/all.png'; // Generic 'All' icon
    } else {
        // Handle media URL. If cat.image starts with http, use it. Else prepend /media/
        let imgSrc = cat.image;
        if (imgSrc && !imgSrc.startsWith('http') && !imgSrc.startsWith('/')) {
            imgSrc = '/media/' + imgSrc;
        }
        img.src = imgSrc || 'https://via.placeholder.com/80?text=' + cat.category.charAt(0);
    }
    img.alt = cat.category;

    const name = document.createElement('span');
    name.className = 'category-name';
    name.textContent = cat.category || 'All';

    div.appendChild(img);
    div.appendChild(name);
    return div;
}

function renderProducts(products) {
    const container = document.querySelector('#products-grid');
    container.innerHTML = '';

    if (products.length === 0) {
        container.innerHTML = '<p>No products found.</p>';
        return;
    }

    products.forEach(p => {
        const card = document.createElement('div');
        card.className = 'product-card';
        card.onclick = () => window.location.href = `/shop/products/${p.id}/`; // Django URL pattern

        // Image Handling
        let imgSrc = p.image;
        if (imgSrc && !imgSrc.startsWith('http') && !imgSrc.startsWith('/')) {
            imgSrc = '/media/' + imgSrc;
        }

        card.innerHTML = `
            <div class="product-image-container">
                <img src="${imgSrc || 'https://via.placeholder.com/300'}" alt="${p.title}" class="product-img">
            </div>
            <div class="product-info">
                <p class="product-brand">${p.brand || 'Brand'}</p>
                <h3 class="product-title">${p.title}</h3>
                <p class="product-price">RS.${p.price}</p>
            </div>
        `;
        container.appendChild(card);
    });
}

// --- Logic Functions ---

function filterByCategory(catName) {
    currentCategory = catName;

    // Update active state visual if needed (optional)

    if (catName === 'All') {
        renderProducts(globalProducts);
    } else {
        // globalProducts has categoryName injected? 
        // Wait, groupedData keys are category names.
        // I injected p.categoryName in loadProducts.
        const filtered = globalProducts.filter(p => p.categoryName === catName);
        renderProducts(filtered);
    }
}

// --- Contact Form ---
const contactForm = document.querySelector('#contact-form');
if (contactForm) {
    contactForm.addEventListener('submit', async (e) => {
        e.preventDefault();

        const formData = new FormData(contactForm);

        try {
            const response = await fetch('/shop/contact/', {
                method: 'POST',
                headers: {
                    'X-CSRFToken': getCookie('csrftoken')
                },
                body: formData  // Send as FormData, not JSON
            });

            if (response.ok) {
                alert('Message sent successfully!');
                contactForm.reset();
            } else {
                alert('Error sending message. Please try again.');
            }
        } catch (err) {
            console.error('Error:', err);
            alert('Error sending message');
        }
    });
}

function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}