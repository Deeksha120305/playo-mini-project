document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("booking-form");
  if (form) {
    const start = form.querySelector('[name="start_time"]');
    const end = form.querySelector('[name="end_time"]');
    const priceEl = document.getElementById("hourly-price");
    const totalEl = document.getElementById("estimated-total");
    const price = Number(priceEl.dataset.price || 0);
    const update = () => {
      if (!start.value || !end.value) return;
      const [sh, sm] = start.value.split(":").map(Number);
      const [eh, em] = end.value.split(":").map(Number);
      const hours = (eh * 60 + em - sh * 60 - sm) / 60;
      totalEl.textContent = hours > 0 ? "₹" + (hours * price).toFixed(2) : "Choose valid times";
    };
    start.addEventListener("change", update);
    end.addEventListener("change", update);
    update();
  }
});
