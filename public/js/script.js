document.addEventListener('DOMContentLoaded', () => {
  const year = document.getElementById('year');
  if (year) year.textContent = new Date().getFullYear();
  document.querySelectorAll('#navLinks .nav-link').forEach(link => {
    link.addEventListener('click', () => {
      const menu = document.getElementById('navLinks');
      if (menu && menu.classList.contains('show')) bootstrap.Collapse.getOrCreateInstance(menu).hide();
    });
  });

  const planSelect = document.getElementById('whatsapp_plan_select');
  const trialCta = document.getElementById('whatsapp_trial_cta');
  if (planSelect && trialCta) {
    const number = planSelect.dataset.whatsappNumber || '';
    const defaultMessage =
      planSelect.dataset.defaultMessage ||
      'Hello FitZone, I would like to know more about your gym membership and free trial.';
    const updateLink = () => {
      if (!number) return;
      const selectedPlan = planSelect.value.trim();
      const message = selectedPlan
        ? `Hello FitZone, I am interested in the ${selectedPlan} plan and would like to know more about the membership and free trial.`
        : defaultMessage;
      trialCta.href = `https://wa.me/${number}?text=${encodeURIComponent(message)}`;
    };
    planSelect.addEventListener('change', updateLink);
    updateLink();
  }
});
