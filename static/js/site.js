document.addEventListener("DOMContentLoaded", function () {
  document.querySelectorAll("form").forEach(function (form) {
    form.addEventListener("submit", function () {
      var button = form.querySelector(
        'button[type="submit"]:not([data-no-loading]),button:not([type]),input[type="submit"]',
      );
      if (button && form.checkValidity()) {
        button.dataset.originalText = button.textContent;
        button.disabled = true;
        button.classList.add("is-loading");
        button.setAttribute("aria-busy", "true");
      }
    });
  });
});
