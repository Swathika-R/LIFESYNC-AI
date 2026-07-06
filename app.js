// LifeSync AI – app.js

// ── Sidebar Toggle ────────────────────────────────────────
const sidebarToggle = document.getElementById('sidebarToggle');
if (sidebarToggle) {
  sidebarToggle.addEventListener('click', () => {
    if (window.innerWidth <= 768) {
      document.body.classList.toggle('sidebar-open');
    } else {
      document.body.classList.toggle('sidebar-collapsed');
    }
  });
}

// Close sidebar on mobile when nav link clicked
document.querySelectorAll('.sidebar-nav .nav-link').forEach(link => {
  link.addEventListener('click', () => {
    if (window.innerWidth <= 768) {
      document.body.classList.remove('sidebar-open');
    }
  });
});

// ── Dark Mode ─────────────────────────────────────────────
const darkToggle = document.getElementById('darkToggle');
const html = document.documentElement;

// Restore saved preference
if (localStorage.getItem('theme') === 'dark') {
  html.setAttribute('data-theme', 'dark');
  if (darkToggle) darkToggle.innerHTML = '<i class="fas fa-sun"></i>';
}

if (darkToggle) {
  darkToggle.addEventListener('click', () => {
    const isDark = html.getAttribute('data-theme') === 'dark';
    html.setAttribute('data-theme', isDark ? 'light' : 'dark');
    darkToggle.innerHTML = isDark
      ? '<i class="fas fa-moon"></i>'
      : '<i class="fas fa-sun"></i>';
    localStorage.setItem('theme', isDark ? 'light' : 'dark');
  });
}

// ── Text-to-Speech for Recommendations ───────────────────
function speakRecommendations() {
  if (!window.speechSynthesis) return;
  const items = document.querySelectorAll('.rec-text');
  if (!items.length) return;
  const text = Array.from(items).map(el => el.textContent.trim()).join('. ');
  const utter = new SpeechSynthesisUtterance(text);
  utter.rate = 0.95;
  window.speechSynthesis.cancel();
  window.speechSynthesis.speak(utter);
}

// Add TTS button dynamically if recommendations exist
document.addEventListener('DOMContentLoaded', () => {
  const recCards = document.querySelectorAll('.rec-card');
  recCards.forEach(card => {
    if (card.querySelectorAll('.rec-text').length > 0) {
      const btn = document.createElement('button');
      btn.className = 'btn btn-sm btn-outline-primary mt-3';
      btn.innerHTML = '<i class="fas fa-volume-up me-1"></i>Read Aloud';
      btn.onclick = speakRecommendations;
      card.appendChild(btn);
    }
  });

  // Auto-dismiss alerts after 4s
  document.querySelectorAll('.alert').forEach(alert => {
    setTimeout(() => {
      const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
      bsAlert.close();
    }, 4000);
  });
});
