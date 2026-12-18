const metric = document.getElementById('metric');
if (metric) metric.addEventListener('change', () => {
  document.querySelectorAll('.chart-panel').forEach(panel => {
    panel.hidden = panel.dataset.metric !== metric.value;
  });
});
const previous = document.getElementById('show-previous');
if (previous) previous.addEventListener('change', () => {
  document.querySelectorAll('.previous-series').forEach(series => {
    series.toggleAttribute('hidden', !previous.checked);
  });
});
