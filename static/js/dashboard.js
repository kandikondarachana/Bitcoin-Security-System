document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll(".stat").forEach((card, index) => {
    card.style.animationDelay = `${index * 80}ms`;
  });
});
