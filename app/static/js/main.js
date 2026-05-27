// Mobile nav toggle
document.addEventListener("DOMContentLoaded", () => {
  const toggle = document.querySelector(".menu-toggle");
  const navbar = document.querySelector(".navbar");
  if (toggle && navbar) {
    toggle.addEventListener("click", () => navbar.classList.toggle("open"));
  }

  // Auto-dismiss flash messages
  document.querySelectorAll(".alert[data-dismiss-after]").forEach((el) => {
    const ms = parseInt(el.dataset.dismissAfter, 10) || 5000;
    setTimeout(() => {
      el.style.transition = "opacity .4s, transform .4s";
      el.style.opacity = "0";
      el.style.transform = "translateY(-8px)";
      setTimeout(() => el.remove(), 400);
    }, ms);
  });

  // Confirm-delete forms
  document.querySelectorAll("form[data-confirm]").forEach((f) => {
    f.addEventListener("submit", (e) => {
      const msg = f.dataset.confirm || "Подтвердите действие.";
      if (!window.confirm(msg)) e.preventDefault();
    });
  });
});
