# Chart.js

Source: https://www.chartjs.org/docs/latest/getting-started/

```html
<div>
  <canvas id="myChart"></canvas>
</div>
<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
<script>
  const ctx = document.getElementById('myChart');
  new Chart(ctx, {
    type: 'bar',
    data: {
      labels: ['Red', 'Blue', 'Yellow', 'Green', 'Purple', 'Orange'],
      datasets: [{ label: '# of Votes', data: [12, 19, 3, 5, 2, 3], borderWidth: 1 }]
    },
    options: { scales: { y: { beginAtZero: true } } }
  });
</script>
```
- "It's recommended to give the chart its own container for responsiveness."
- Install options: npm or CDN (https://www.chartjs.org/docs/latest/getting-started/installation). **Pin a version** in the CDN URL (e.g. `chart.js@4`) so deploys are reproducible.

## Project charts
| View | Chart | Data file |
|------|-------|-----------|
| Top skills | Horizontal bar (`indexAxis: 'y'`), share of postings | `skills.json` |
| Top words | Horizontal bar | `top_words.json` |
| Top phrases | Horizontal bar, sorted by LLR | `collocations.json` |
| Employer sentiment (reviews) | Bar of mean compound per company; bar per star rating 1–5 | `sentiment.json` |
| Companies | Sortable table + bar of mean compound | `companies.json` |
| Locations / titles | Tables with search filter | `locations.json`, `titles.json` |
| Find Skills for Job Posting | Skill chips + small horizontal bar of top words | live, from Pyodide |
