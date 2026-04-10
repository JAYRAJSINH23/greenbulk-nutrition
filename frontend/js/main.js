// ============================================================
// GreenBulk Nutrition - Main JavaScript
// Handles: Cart, Wishlist, Animations, Navbar, Toasts, Auth
// ============================================================

// ─── Cart System ─────────────────────────────────────────────
const Cart = {
  items: JSON.parse(localStorage.getItem('gb_cart') || '[]'),

  save() { localStorage.setItem('gb_cart', JSON.stringify(this.items)); },

  add(product) {
    const existing = this.items.find(i => i.id === product.id && i.variant === product.variant);
    if (existing) {
      existing.qty += product.qty || 1;
    } else {
      this.items.push({ ...product, qty: product.qty || 1 });
    }
    this.save();
    this.updateCount();
    showToast(`${product.name} added to cart! 🛒`);
  },

  remove(id, variant) {
    this.items = this.items.filter(i => !(i.id === id && i.variant === variant));
    this.save();
    this.updateCount();
  },

  update(id, variant, qty) {
    const item = this.items.find(i => i.id === id && i.variant === variant);
    if (item) {
      if (qty <= 0) { this.remove(id, variant); return; }
      item.qty = qty;
      this.save();
    }
  },

  clear() { this.items = []; this.save(); this.updateCount(); },

  getTotal() {
    return this.items.reduce((sum, i) => sum + (i.price * i.qty), 0);
  },

  getCount() {
    return this.items.reduce((sum, i) => sum + i.qty, 0);
  },

  updateCount() {
    document.querySelectorAll('.cart-count').forEach(el => {
      const count = this.getCount();
      el.textContent = count;
      el.style.display = count > 0 ? 'flex' : 'none';
    });
  }
};

// ─── Wishlist System ──────────────────────────────────────────
const Wishlist = {
  items: JSON.parse(localStorage.getItem('gb_wishlist') || '[]'),

  save() { localStorage.setItem('gb_wishlist', JSON.stringify(this.items)); },

  toggle(product) {
    const idx = this.items.findIndex(i => i.id === product.id);
    if (idx > -1) {
      this.items.splice(idx, 1);
      showToast('Removed from wishlist', 'info');
      return false;
    } else {
      this.items.push(product);
      showToast('Added to wishlist ❤️');
      return true;
    }
  },

  has(id) { return this.items.some(i => i.id === id); },

  count() { return this.items.length; }
};

// ─── Auth System ──────────────────────────────────────────────
const Auth = {
  getUser() {
    const u = localStorage.getItem('gb_user');
    return u ? JSON.parse(u) : null;
  },

  getToken() { return localStorage.getItem('gb_token'); },

  getRefreshToken() { return localStorage.getItem('gb_refresh_token'); },

  setTokens(access, refresh) {
    if (access) localStorage.setItem('gb_token', access);
    if (refresh) localStorage.setItem('gb_refresh_token', refresh);
  },

  isLoggedIn() { return !!this.getToken(); },

  isAdmin() {
    const u = this.getUser();
    return u && u.role === 'admin';
  },

  logout() {
    localStorage.removeItem('gb_token');
    localStorage.removeItem('gb_refresh_token');
    localStorage.removeItem('gb_user');
    Cart.clear();
    window.location.href = '/frontend/login.html';
  }
};

// ─── API Helper ───────────────────────────────────────────────
const API_BASE = 'http://127.0.0.1:5000/api';

async function tryRefreshAccessToken() {
  const rt = Auth.getRefreshToken();
  if (!rt) return false;
  try {
    const res = await fetch(`${API_BASE}/auth/refresh`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ refresh_token: rt }),
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok || !data.success || !data.data) return false;
    const d = data.data;
    Auth.setTokens(d.access_token || d.token, d.refresh_token);
    return true;
  } catch {
    return false;
  }
}

async function apiCall(endpoint, options = {}) {
  const doFetch = (token) => {
    const headers = { 'Content-Type': 'application/json', ...options.headers };
    if (token) headers['Authorization'] = `Bearer ${token}`;
    return fetch(`${API_BASE}${endpoint}`, { ...options, headers });
  };

  try {
    let token = Auth.getToken();
    let res = await doFetch(token);
    if (res.status === 401 && endpoint !== '/auth/refresh' && endpoint !== '/auth/login') {
      const ok = await tryRefreshAccessToken();
      if (ok) res = await doFetch(Auth.getToken());
    }
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      const msg =
        data.message ||
        (data.errors && (typeof data.errors === 'string' ? data.errors : JSON.stringify(data.errors))) ||
        'Request failed';
      throw new Error(msg);
    }
    if (data.success === false) {
      throw new Error(data.message || 'Request failed');
    }
    return data;
  } catch (err) {
    console.error('API Error:', err);
    throw err;
  }
}

// ─── Toast Notifications ──────────────────────────────────────
function showToast(message, type = 'success', duration = 3500) {
  let container = document.querySelector('.toast-container');
  if (!container) {
    container = document.createElement('div');
    container.className = 'toast-container';
    document.body.appendChild(container);
  }

  const icons = { success: '✅', error: '❌', warning: '⚠️', info: 'ℹ️' };
  const toast = document.createElement('div');
  toast.className = `toast ${type !== 'success' ? type : ''}`;
  toast.innerHTML = `<span>${icons[type] || icons.success}</span><span>${message}</span>`;
  container.appendChild(toast);

  setTimeout(() => {
    toast.style.opacity = '0';
    toast.style.transform = 'translateX(20px)';
    toast.style.transition = 'all 0.3s ease';
    setTimeout(() => toast.remove(), 300);
  }, duration);
}

// ─── Page Loader ──────────────────────────────────────────────
function hideLoader() {
  const loader = document.getElementById('page-loader');
  if (loader) {
    loader.classList.add('fade-out');
    setTimeout(() => loader.remove(), 500);
  }
}

// ─── Scroll Animations ────────────────────────────────────────
function initAnimations() {
  const elements = document.querySelectorAll('.fade-in, .slide-left, .slide-right');
  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.classList.add('visible');
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.15 });
  elements.forEach(el => observer.observe(el));
}

// ─── Sticky Navbar ────────────────────────────────────────────
function initNavbar() {
  const navbar = document.querySelector('.navbar');
  if (!navbar) return;

  window.addEventListener('scroll', () => {
    navbar.classList.toggle('scrolled', window.scrollY > 20);
  });

  // Mobile menu toggle
  const hamburger = document.querySelector('.hamburger');
  const mobileNav = document.querySelector('.mobile-nav');
  if (hamburger && mobileNav) {
    hamburger.addEventListener('click', () => {
      mobileNav.classList.toggle('open');
    });
  }

  // Update active nav link
  const currentPage = window.location.pathname.split('/').pop() || 'index.html';
  document.querySelectorAll('.nav-link, .mobile-nav .nav-link').forEach(link => {
    const href = link.getAttribute('href');
    if (href && href.includes(currentPage)) link.classList.add('active');
  });
}

// ─── Product Wishlist Buttons ─────────────────────────────────
function initWishlistButtons() {
  document.querySelectorAll('.product-wishlist').forEach(btn => {
    const id = btn.dataset.id;
    if (Wishlist.has(id)) btn.classList.add('active');

    btn.addEventListener('click', (e) => {
      e.preventDefault(); e.stopPropagation();
      const product = {
        id: btn.dataset.id,
        name: btn.dataset.name,
        price: parseFloat(btn.dataset.price),
        image: btn.dataset.image
      };
      const added = Wishlist.toggle(product);
      btn.classList.toggle('active', added);
      Wishlist.save();
    });
  });
}

// ─── Tab System ───────────────────────────────────────────────
function initTabs() {
  document.querySelectorAll('.tab-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      const target = btn.dataset.tab;
      document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
      document.querySelectorAll('.tab-pane').forEach(p => p.classList.remove('active'));
      btn.classList.add('active');
      const pane = document.getElementById(target);
      if (pane) pane.classList.add('active');
    });
  });
}

// ─── Quantity Controls ────────────────────────────────────────
function initQtyControls() {
  document.querySelectorAll('.qty-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      const input = btn.parentElement.querySelector('.qty-input');
      if (!input) return;
      let val = parseInt(input.value) || 1;
      if (btn.classList.contains('qty-minus')) val = Math.max(1, val - 1);
      if (btn.classList.contains('qty-plus')) val = val + 1;
      input.value = val;
      input.dispatchEvent(new Event('change'));
    });
  });
}

// ─── Filter Tags ──────────────────────────────────────────────
function initFilterTags() {
  document.querySelectorAll('.filter-tag').forEach(tag => {
    tag.addEventListener('click', () => {
      const group = tag.dataset.group;
      if (group) {
        document.querySelectorAll(`.filter-tag[data-group="${group}"]`).forEach(t => t.classList.remove('active'));
      }
      tag.classList.toggle('active');
      if (typeof filterProducts === 'function') filterProducts();
    });
  });
}

// ─── Countdown Timer ─────────────────────────────────────────
function initCountdown(elementId, targetDate) {
  const el = document.getElementById(elementId);
  if (!el) return;

  function update() {
    const diff = new Date(targetDate) - new Date();
    if (diff <= 0) { el.textContent = 'Offer Ended'; return; }
    const h = Math.floor(diff / 3600000);
    const m = Math.floor((diff % 3600000) / 60000);
    const s = Math.floor((diff % 60000) / 1000);
    el.innerHTML = `
      <span class="cd-unit">${String(h).padStart(2,'0')}<small>H</small></span>
      <span class="cd-sep">:</span>
      <span class="cd-unit">${String(m).padStart(2,'0')}<small>M</small></span>
      <span class="cd-sep">:</span>
      <span class="cd-unit">${String(s).padStart(2,'0')}<small>S</small></span>
    `;
  }
  update();
  setInterval(update, 1000);
}

// ─── Star Rating Display ──────────────────────────────────────
function renderStars(rating, max = 5) {
  let html = '';
  for (let i = 1; i <= max; i++) {
    if (rating >= i) html += '★';
    else if (rating >= i - 0.5) html += '½';
    else html += '☆';
  }
  return `<span class="stars">${html}</span>`;
}

// ─── Price Formatter ──────────────────────────────────────────
function formatPrice(amount) {
  return '₹' + amount.toLocaleString('en-IN');
}

// ─── Lazy Load Images ─────────────────────────────────────────
function initLazyLoad() {
  const imgs = document.querySelectorAll('img[data-src]');
  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        const img = entry.target;
        img.src = img.dataset.src;
        img.removeAttribute('data-src');
        observer.unobserve(img);
      }
    });
  });
  imgs.forEach(img => observer.observe(img));
}

// ─── Newsletter Form ──────────────────────────────────────────
function initNewsletter() {
  const form = document.getElementById('newsletter-form');
  if (!form) return;
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const email = form.querySelector('input[type="email"]').value;
    if (!email) return;
    showToast('Thanks for subscribing! 🎉');
    form.reset();
  });
}

// ─── Smooth Scroll ────────────────────────────────────────────
document.querySelectorAll('a[href^="#"]').forEach(a => {
  a.addEventListener('click', (e) => {
    const target = document.querySelector(a.getAttribute('href'));
    if (target) {
      e.preventDefault();
      target.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  });
});

// ─── Init on DOM Ready ────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  hideLoader();
  initNavbar();
  initAnimations();
  initWishlistButtons();
  initTabs();
  initQtyControls();
  initFilterTags();
  initLazyLoad();
  initNewsletter();
  Cart.updateCount();
});
