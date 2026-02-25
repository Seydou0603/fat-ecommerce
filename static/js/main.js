/* ========================================
   FAT - Main JavaScript
   Modern Fluid E-commerce
   ======================================== */

document.addEventListener('DOMContentLoaded', function() {

    // ---------- Navbar Scroll Effect ----------
    const navbar = document.getElementById('navbar');
    if (navbar) {
        let lastScroll = 0;
        window.addEventListener('scroll', function() {
            const currentScroll = window.scrollY;
            if (currentScroll > 50) {
                navbar.classList.add('scrolled');
            } else {
                navbar.classList.remove('scrolled');
            }
            lastScroll = currentScroll;
        }, { passive: true });
    }

    // ---------- Scroll to Top ----------
    const scrollTopBtn = document.getElementById('scroll-top');
    if (scrollTopBtn) {
        window.addEventListener('scroll', function() {
            if (window.scrollY > 400) {
                scrollTopBtn.classList.add('visible');
            } else {
                scrollTopBtn.classList.remove('visible');
            }
        }, { passive: true });

        scrollTopBtn.addEventListener('click', function() {
            window.scrollTo({ top: 0, behavior: 'smooth' });
        });
    }

    // ---------- Legacy Mobile Menu Toggle (desktop tablet) ----------
    const mobileToggle = document.getElementById('mobile-toggle');
    const mobileMenu = document.getElementById('mobile-menu');
    if (mobileToggle && mobileMenu) {
        mobileToggle.addEventListener('click', function(e) {
            e.stopPropagation();
            const isActive = mobileMenu.classList.contains('active');
            if (isActive) {
                closeMobileMenu();
            } else {
                mobileMenu.classList.add('active');
                this.classList.add('active');
                document.body.style.overflow = 'hidden';
            }
        });

        mobileMenu.querySelectorAll('a').forEach(link => {
            link.addEventListener('click', function() {
                if (!this.getAttribute('onclick')) {
                    closeMobileMenu();
                }
            });
        });

        document.addEventListener('click', function(e) {
            if (!mobileToggle.contains(e.target) && !mobileMenu.contains(e.target)) {
                closeMobileMenu();
            }
        });

        document.addEventListener('keydown', function(e) {
            if (e.key === 'Escape' && mobileMenu.classList.contains('active')) {
                closeMobileMenu();
            }
        });
    }

    function closeMobileMenu() {
        if (mobileMenu) mobileMenu.classList.remove('active');
        if (mobileToggle) mobileToggle.classList.remove('active');
        document.body.style.overflow = '';
    }

    // ---------- Mobile App: Fullscreen Menu ----------
    const fsMenu = document.getElementById('mobile-fullscreen-menu');
    const fsMenuBtn = document.getElementById('bottom-nav-menu-btn');
    const fsCloseBtn = document.getElementById('mobile-fs-close');

    let savedScrollY = 0;

    function openFullscreenMenu() {
        if (!fsMenu) return;
        savedScrollY = window.scrollY;
        document.body.style.top = `-${savedScrollY}px`;
        document.body.classList.add('mobile-menu-open');
        fsMenu.classList.add('active');
    }

    function closeFullscreenMenu() {
        if (!fsMenu) return;
        fsMenu.classList.remove('active');
        document.body.classList.remove('mobile-menu-open');
        document.body.style.top = '';
        window.scrollTo(0, savedScrollY);
    }

    if (fsMenuBtn) {
        fsMenuBtn.addEventListener('click', function(e) {
            e.preventDefault();
            openFullscreenMenu();
        });
    }

    if (fsCloseBtn) {
        fsCloseBtn.addEventListener('click', function() {
            closeFullscreenMenu();
        });
    }

    if (fsMenu) {
        document.addEventListener('keydown', function(e) {
            if (e.key === 'Escape' && fsMenu.classList.contains('active')) {
                closeFullscreenMenu();
            }
        });

        fsMenu.querySelectorAll('.mobile-fs-link').forEach(function(link) {
            link.addEventListener('click', function() {
                closeFullscreenMenu();
            });
        });
    }

    // ---------- Mobile App: Bottom Nav - hide on scroll down, show on scroll up ----------
    const bottomNav = document.getElementById('mobile-bottom-nav');
    if (bottomNav) {
        let lastScrollY = 0;
        let ticking = false;

        window.addEventListener('scroll', function() {
            if (!ticking) {
                window.requestAnimationFrame(function() {
                    const currentScrollY = window.scrollY;
                    if (currentScrollY > lastScrollY && currentScrollY > 100) {
                        bottomNav.style.transform = 'translateY(100%)';
                    } else {
                        bottomNav.style.transform = 'translateY(0)';
                    }
                    bottomNav.style.transition = 'transform 0.3s cubic-bezier(0.32, 0.72, 0, 1)';
                    lastScrollY = currentScrollY;
                    ticking = false;
                });
                ticking = true;
            }
        }, { passive: true });
    }

    // ---------- Mobile App: Sync bottom cart badge ----------
    const bottomCartCount = document.getElementById('bottom-cart-count');
    if (bottomCartCount) {
        const observer = new MutationObserver(function() {
            const mainCount = document.getElementById('cart-count');
            if (mainCount) {
                bottomCartCount.textContent = mainCount.textContent;
            }
        });
        const mainCartCount = document.getElementById('cart-count');
        if (mainCartCount) {
            observer.observe(mainCartCount, { childList: true, characterData: true, subtree: true });
        }
    }

    // ---------- Toast Notification System ----------
    window.showToast = function(message, type = 'success') {
        const container = document.getElementById('toast-container');
        if (!container) return;

        const toast = document.createElement('div');
        toast.className = `toast ${type === 'error' ? 'toast-error' : ''}`;
        toast.innerHTML = `
            <i class="fas ${type === 'error' ? 'fa-exclamation-circle' : 'fa-check-circle'}"></i>
            <span>${message}</span>
        `;
        container.appendChild(toast);

        setTimeout(() => {
            toast.style.animation = 'toastOut 0.3s ease forwards';
            setTimeout(() => toast.remove(), 300);
        }, 3500);
    };

    // ---------- AJAX Add to Cart (Global) ----------
    window.addToCart = function(productId, quantity) {
        quantity = quantity || 1;
        const csrfToken = getCSRFToken();

        fetch(`/cart/add/${productId}/`, {
            method: 'POST',
            headers: {
                'X-CSRFToken': csrfToken,
                'X-Requested-With': 'XMLHttpRequest',
                'Content-Type': 'application/x-www-form-urlencoded',
            },
            body: `quantity=${quantity}`,
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                const cartCount = document.getElementById('cart-count');
                if (cartCount) {
                    cartCount.textContent = data.cart_total;
                    cartCount.classList.add('bump');
                    setTimeout(() => cartCount.classList.remove('bump'), 400);
                }
                const bottomCount = document.getElementById('bottom-cart-count');
                if (bottomCount) {
                    bottomCount.textContent = data.cart_total;
                }
                showToast(data.message || 'Produit ajouté au panier !');
            }
        })
        .catch(error => {
            showToast('Erreur lors de l\'ajout au panier', 'error');
        });
    };

    // ---------- AJAX Add to Cart (Button class) ----------
    document.querySelectorAll('.add-to-cart-btn').forEach(function(btn) {
        btn.addEventListener('click', function(e) {
            e.preventDefault();
            const productId = this.dataset.productId;
            const quantity = document.getElementById('quantity-input') ?
                document.getElementById('quantity-input').value : 1;
            addToCart(productId, quantity);
        });
    });

    // ---------- Cart Functions ----------
    window.removeFromCart = function(productId) {
        const csrfToken = getCSRFToken();
        const row = document.querySelector(`tr[data-product-id="${productId}"]`);

        fetch(`/cart/remove/${productId}/`, {
            method: 'POST',
            headers: {
                'X-CSRFToken': csrfToken,
                'X-Requested-With': 'XMLHttpRequest',
            },
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                if (row) {
                    row.style.opacity = '0';
                    row.style.transform = 'translateX(-20px)';
                    row.style.transition = 'all 0.3s ease';
                    setTimeout(() => {
                        row.remove();
                        updateCartSummary(data.cart_total, data.cart_total_price);
                        if (data.cart_total === 0) {
                            location.reload();
                        }
                    }, 300);
                }
                showToast('Produit retiré du panier');
            }
        });
    };

    window.updateCartQuantity = function(productId, quantity) {
        if (quantity < 1) {
            removeFromCart(productId);
            return;
        }

        const csrfToken = getCSRFToken();

        fetch(`/cart/update/${productId}/`, {
            method: 'POST',
            headers: {
                'X-CSRFToken': csrfToken,
                'X-Requested-With': 'XMLHttpRequest',
                'Content-Type': 'application/x-www-form-urlencoded',
            },
            body: `quantity=${quantity}`,
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                // Refresh page for simplicity
                location.reload();
            }
        });
    };

    // ---------- AJAX Cart Remove (class-based) ----------
    document.querySelectorAll('.cart-remove-btn').forEach(function(btn) {
        btn.addEventListener('click', function(e) {
            e.preventDefault();
            const productId = this.dataset.productId;
            removeFromCart(productId);
        });
    });

    // ---------- Cart Quantity Update ----------
    document.querySelectorAll('.cart-quantity-input').forEach(function(input) {
        input.addEventListener('change', function() {
            const productId = this.dataset.productId;
            const quantity = parseInt(this.value);

            if (quantity < 1) {
                this.value = 1;
                return;
            }

            updateCartQuantity(productId, quantity);
        });
    });

    // ---------- Quantity Selector (+/-) ----------
    document.querySelectorAll('.qty-minus').forEach(function(btn) {
        btn.addEventListener('click', function() {
            const input = this.parentElement.querySelector('input');
            let val = parseInt(input.value);
            if (val > 1) {
                input.value = val - 1;
                input.dispatchEvent(new Event('change'));
            }
        });
    });

    document.querySelectorAll('.qty-plus').forEach(function(btn) {
        btn.addEventListener('click', function() {
            const input = this.parentElement.querySelector('input');
            let val = parseInt(input.value);
            input.value = val + 1;
            input.dispatchEvent(new Event('change'));
        });
    });

    // ---------- Product Image Gallery ----------
    document.querySelectorAll('.thumbnails img').forEach(function(thumb) {
        thumb.addEventListener('click', function() {
            const mainImage = document.getElementById('mainProductImage');
            if (mainImage && this.dataset.full) {
                mainImage.src = this.dataset.full;
                document.querySelectorAll('.thumbnails img').forEach(t => t.classList.remove('active'));
                this.classList.add('active');
            }
        });
    });

    // ---------- Auto-close alerts ----------
    document.querySelectorAll('.alert').forEach(function(alert) {
        setTimeout(() => {
            alert.style.animation = 'fadeOut 0.4s ease forwards';
            setTimeout(() => alert.remove(), 400);
        }, 5000);
    });

    // ---------- AJAX Toggle Favorite ----------
    document.querySelectorAll('.product-fav-btn').forEach(function(btn) {
        btn.addEventListener('click', function(e) {
            e.preventDefault();
            e.stopPropagation();
            const productId = this.dataset.productId;
            const csrfToken = getCSRFToken();
            const button = this;

            fetch(`/products/favorite/${productId}/`, {
                method: 'POST',
                headers: {
                    'X-CSRFToken': csrfToken,
                    'X-Requested-With': 'XMLHttpRequest',
                },
            })
            .then(response => {
                if (response.status === 302 || response.redirected) {
                    // User not logged in, redirect to login
                    window.location.href = '/accounts/login/';
                    return null;
                }
                return response.json();
            })
            .then(data => {
                if (!data) return;
                if (data.success) {
                    // Toggle visual state
                    button.classList.toggle('is-fav', data.is_favorite);
                    // Animate
                    button.classList.add('heart-pop');
                    setTimeout(() => button.classList.remove('heart-pop'), 500);
                    // Update icon
                    const icon = button.querySelector('i');
                    if (icon) {
                        icon.className = data.is_favorite ? 'fas fa-heart' : 'far fa-heart';
                    }
                    showToast(data.message);
                }
            })
            .catch(() => {
                showToast('Connectez-vous pour ajouter aux favoris', 'error');
            });
        });
    });

    // ---------- Sort Change ----------
    const sortSelect = document.getElementById('sort-select');
    if (sortSelect) {
        sortSelect.addEventListener('change', function() {
            const url = new URL(window.location);
            url.searchParams.set('sort', this.value);
            window.location = url;
        });
    }

    // ---------- Smooth Reveal on Scroll ----------
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -30px 0px'
    };

    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.style.opacity = '1';
                entry.target.style.transform = 'translateY(0)';
                observer.unobserve(entry.target);
            }
        });
    }, observerOptions);

    document.querySelectorAll('.animate-on-scroll').forEach(el => {
        el.style.opacity = '0';
        el.style.transform = 'translateY(20px)';
        el.style.transition = 'all 0.6s cubic-bezier(0.4, 0, 0.2, 1)';
        observer.observe(el);
    });


});

// ---------- Helper Functions ----------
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

/** Retourne le token CSRF (cookie ou champ caché du formulaire). Évite "CSRF cookie not set". */
function getCSRFToken() {
    let token = getCookie('csrftoken');
    if (!token) {
        const input = document.querySelector('input[name="csrfmiddlewaretoken"]');
        if (input) token = input.value;
    }
    return token;
}

function formatPrice(price) {
    const numPrice = parseFloat(price) || 0;
    return Math.round(numPrice).toLocaleString('fr-FR');
}

function updateCartSummary(total, totalPrice) {
    const cartCount = document.getElementById('cart-count');
    if (cartCount) cartCount.textContent = total;

    const bottomCount = document.getElementById('bottom-cart-count');
    if (bottomCount) bottomCount.textContent = total;

    const cartTotal = document.querySelectorAll('.cart-total-value');
    cartTotal.forEach(el => {
        el.textContent = formatPrice(totalPrice) + ' FCFA';
    });
}

// Fade out animation
const styleSheet = document.createElement('style');
styleSheet.textContent = `
    @keyframes fadeOut {
        from { opacity: 1; transform: translateY(0); }
        to { opacity: 0; transform: translateY(-10px); }
    }
`;
document.head.appendChild(styleSheet);
