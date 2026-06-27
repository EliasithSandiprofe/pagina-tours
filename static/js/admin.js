/* ============================================================
   Eco Natura Tours – admin.js
   ============================================================ */

(function () {
  'use strict';

  // ---------- Sidebar toggle (mobile) ----------
  const sidebar  = document.querySelector('.admin-sidebar');
  const overlay  = document.querySelector('.sidebar-overlay');
  const toggleBtn = document.querySelector('.topbar-toggle');

  function openSidebar() {
    sidebar?.classList.add('show');
    overlay?.classList.add('show');
    document.body.style.overflow = 'hidden';
  }
  function closeSidebar() {
    sidebar?.classList.remove('show');
    overlay?.classList.remove('show');
    document.body.style.overflow = '';
  }

  toggleBtn?.addEventListener('click', openSidebar);
  overlay?.addEventListener('click', closeSidebar);

  // ---------- Auto-dismiss flash alerts ----------
  document.querySelectorAll('.alert-dismissible').forEach(alert => {
    setTimeout(() => {
      alert.style.transition = 'opacity .5s';
      alert.style.opacity = '0';
      setTimeout(() => alert.remove(), 500);
    }, 4000);
  });

  // ---------- Confirm destructive actions ----------
  document.querySelectorAll('[data-confirm]').forEach(el => {
    el.addEventListener('click', e => {
      if (!confirm(el.dataset.confirm)) e.preventDefault();
    });
  });

})();
