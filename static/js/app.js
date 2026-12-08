const FALLBACK_CAR_IMG =
  "https://images.unsplash.com/photo-1503376780353-7e6692767b70?auto=format&fit=crop&w=1200&q=80";

function formatPrice(amount) {
  return (
    "PKR " +
    new Intl.NumberFormat("en-PK", {
      maximumFractionDigits: 0,
    }).format(Number(amount || 0))
  );
}

function escapeHtml(value) {
  return String(value ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function validateGmail(email) {
  const normalized = String(email || "").trim().toLowerCase();
  return /^[a-zA-Z0-9._%+-]+@gmail\.com$/.test(normalized);
}

function validatePakistanPhone(phone) {
  const cleaned = String(phone || "").replace(/[\s\-()]/g, "");
  return /^(\+92|92|0)(3\d{9}|[2-9]\d{8,9})$/.test(cleaned);
}

function validatePassword(password) {
  const p = String(password || "");
  const missing = [];
  if (p.length < 8) missing.push("8+ characters");
  if (!/[A-Z]/.test(p)) missing.push("an uppercase letter");
  if (!/[a-z]/.test(p)) missing.push("a lowercase letter");
  if (!/[0-9]/.test(p)) missing.push("a number");
  if (!/[^A-Za-z0-9]/.test(p)) missing.push("a special character");
  return {
    valid: missing.length === 0,
    message: missing.length
      ? `Password must include ${missing.join(", ")}.`
      : "",
  };
}

async function apiFetch(url, options = {}) {
  const config = {
    credentials: "same-origin",
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    },
  };
  const response = await fetch(url, config);
  let data = null;
  try {
    data = await response.json();
  } catch {
    data = null;
  }
  if (!response.ok) {
    const message =
      (data && (data.detail || data.message)) ||
      `Request failed (${response.status})`;
    const error = new Error(message);
    error.status = response.status;
    throw error;
  }
  return data;
}

function statusBadgeClass(status) {
  switch (String(status || "").toUpperCase()) {
    case "CONFIRMED":
      return "bg-indigo-100 text-indigo-800 border-indigo-200";
    case "PAID":
      return "bg-sky-100 text-sky-800 border-sky-200";
    case "DELIVERED":
      return "bg-emerald-100 text-emerald-800 border-emerald-200";
    case "CANCELLED":
      return "bg-red-100 text-red-800 border-red-200";
    default:
      return "bg-amber-100 text-amber-800 border-amber-200";
  }
}

async function logout() {
  try {
    await apiFetch("/api/auth/logout", { method: "POST" });
  } finally {
    window.location.href = "/login.html";
  }
}

async function initNavbar(activePath) {
  const navContainer = document.getElementById("navbar-root");
  if (!navContainer) return;

  let user = null;
  let cartCount = 0;

  try {
    user = await apiFetch("/api/auth/me");
    if (user) {
      try {
        const cart = await apiFetch("/api/cart");
        cartCount = (cart.items || []).reduce((sum, item) => sum + item.quantity, 0);
      } catch {
        cartCount = 0;
      }
    }
  } catch {
    user = null;
  }

  const linkClass = (path) =>
    activePath === path
      ? "text-white font-semibold border-b-2 border-[#e63946] pb-1"
      : "text-slate-300 hover:text-white transition pb-1";

  let navLinks = "";
  if (user && user.role === "ADMIN") {
    navLinks = `
      <a href="/dashboard.html" class="${linkClass("/dashboard.html")}">Dashboard</a>
      <a href="/admin-orders.html" class="${linkClass("/admin-orders.html")}">Orders</a>
      <a href="/admin-cars.html" class="${linkClass("/admin-cars.html")}">Manage Cars</a>
      <a href="/shop.html" class="${linkClass("/shop.html")}">Showroom</a>
    `;
  } else if (user) {
    navLinks = `
      <a href="/shop.html" class="${linkClass("/shop.html")}">Showroom</a>
      <a href="/cart.html" class="${linkClass("/cart.html")} inline-flex items-center gap-1.5">
        <span>Cart</span>
        <span id="nav-cart-count" class="inline-flex items-center justify-center min-w-[20px] h-5 px-1.5 text-xs font-bold rounded-full bg-[#e63946] text-white">${cartCount}</span>
      </a>
      <a href="/orders.html" class="${linkClass("/orders.html")}">My Orders</a>
    `;
  } else {
    navLinks = `
      <a href="/login.html" class="${linkClass("/login.html")}">Sign In</a>
    `;
  }

  const userControls = user
    ? `
      <div class="flex items-center gap-3">
        <div class="hidden sm:flex items-center gap-2 text-xs text-slate-300 bg-white/5 border border-white/10 rounded-full px-3 py-1.5">
          <span class="font-medium text-white">${escapeHtml(user.name)}</span>
          <span class="px-2 py-0.5 rounded-full text-[10px] font-bold uppercase tracking-wider ${
            user.role === "ADMIN" ? "bg-sky-500/20 text-sky-300" : "bg-white/10 text-slate-200"
          }">${escapeHtml(user.role)}</span>
        </div>
        <button id="logout-btn" type="button" class="px-4 py-1.5 rounded-md border border-white/40 text-xs font-semibold text-white hover:bg-white hover:text-[#0b111e] transition cursor-pointer">
          Logout
        </button>
      </div>
    `
    : `
      <a href="/login.html" class="px-4 py-1.5 rounded-md border border-white/40 text-xs font-semibold text-white hover:bg-white hover:text-[#0b111e] transition">
        Showroom Access
      </a>
    `;

  navContainer.innerHTML = `
    <header class="bg-[#111318]/95 backdrop-blur text-white border-b border-white/10 sticky top-0 z-40">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="flex items-center justify-between h-16">
          <a href="${user ? (user.role === "ADMIN" ? "/dashboard.html" : "/shop.html") : "/login.html"}" class="flex items-center gap-2.5 group">
            <svg class="w-8 h-8 text-[#e63946]" viewBox="0 0 48 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
              <path d="M4 16h3l4-7h15l6 5h9c2 0 3 1 3 3v2H4v-3z"/>
              <circle cx="13" cy="19" r="3" fill="#111318" stroke="currentColor"/>
              <circle cx="36" cy="19" r="3" fill="#111318" stroke="currentColor"/>
            </svg>
            <div class="leading-tight">
              <span class="block text-sm font-bold tracking-[0.22em]">SOLEH AUTOS</span>
              <span class="block text-[9px] tracking-[0.28em] text-slate-400">SHOWROOM</span>
            </div>
          </a>

          <nav class="hidden md:flex items-center gap-8 text-sm">
            ${navLinks}
          </nav>

          <div class="flex items-center gap-3">
            ${userControls}
            <button id="mobile-menu-btn" type="button" class="md:hidden p-2 rounded-md text-slate-300 hover:text-white hover:bg-white/10 cursor-pointer" aria-label="Toggle menu">
              <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6h16M4 12h16M4 18h16"/>
              </svg>
            </button>
          </div>
        </div>

        <div id="mobile-menu" class="hidden md:hidden pb-4 pt-2 border-t border-white/10 flex flex-col gap-3 text-sm">
          ${navLinks}
        </div>
      </div>
    </header>
  `;

  const logoutBtn = document.getElementById("logout-btn");
  if (logoutBtn) logoutBtn.addEventListener("click", logout);

  const mobileBtn = document.getElementById("mobile-menu-btn");
  const mobileMenu = document.getElementById("mobile-menu");
  if (mobileBtn && mobileMenu) {
    mobileBtn.addEventListener("click", () => {
      mobileMenu.classList.toggle("hidden");
    });
  }

  return user;
}

function renderFooter() {
  const footerRoot = document.getElementById("footer-root");
  if (!footerRoot) return;
  footerRoot.innerHTML = `
    <footer class="bg-[#111318] text-white border-t border-white/10 mt-auto">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 flex flex-col md:flex-row items-start md:items-center justify-between gap-6">
        <div class="flex items-center gap-3">
          <svg class="w-8 h-8 text-[#e63946]" viewBox="0 0 48 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
            <path d="M4 16h3l4-7h15l6 5h9c2 0 3 1 3 3v2H4v-3z"/>
            <circle cx="13" cy="19" r="3" fill="#111318" stroke="currentColor"/>
            <circle cx="36" cy="19" r="3" fill="#111318" stroke="currentColor"/>
          </svg>
          <div>
            <p class="text-sm font-bold tracking-[0.22em]">SOLEH AUTOS</p>
            <p class="text-xs text-slate-400">Curated Luxury & Performance Dealership</p>
          </div>
        </div>
        <div class="flex flex-wrap gap-6 text-xs text-slate-300">
          <a href="/shop.html" class="hover:text-white transition">Showroom</a>
          <a href="/cart.html" class="hover:text-white transition">Cart</a>
          <a href="/orders.html" class="hover:text-white transition">Orders</a>
        </div>
        <div class="text-xs text-slate-400 md:text-right space-y-0.5">
          <p class="text-white font-medium">+92 300 1234567</p>
          <p>info@solehautos.com</p>
          <p>Main Boulevard, Gulberg III, Lahore, Pakistan</p>
        </div>
      </div>
    </footer>
  `;
}

async function refreshCartBadge() {
  const badge = document.getElementById("nav-cart-count");
  if (!badge) return;
  try {
    const cart = await apiFetch("/api/cart");
    const count = (cart.items || []).reduce((sum, item) => sum + item.quantity, 0);
    badge.textContent = String(count);
  } catch {
    // ignore
  }
}
