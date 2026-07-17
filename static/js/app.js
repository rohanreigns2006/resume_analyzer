const form = document.getElementById('analyze-form');
const dropzone = document.getElementById('dropzone');
const fileInput = document.getElementById('resume-input');
const browseBtn = document.getElementById('browse-btn');
const removeFileBtn = document.getElementById('remove-file');
const analyzeBtn = document.getElementById('analyze-btn');
const dropzoneContent = document.getElementById('dropzone-content');
const fileSelected = document.getElementById('file-selected');
const fileName = document.getElementById('file-name');
const fileSize = document.getElementById('file-size');
const emptyState = document.getElementById('empty-state');
const resultsContent = document.getElementById('results-content');
const btnLoader = document.getElementById('btn-loader');
const btnText = document.querySelector('.btn-text');

let selectedFile = null;

browseBtn.addEventListener('click', (e) => {
  e.stopPropagation();
  fileInput.click();
});

dropzone.addEventListener('click', () => {
  if (!selectedFile) fileInput.click();
});

fileInput.addEventListener('change', () => {
  if (fileInput.files.length) setFile(fileInput.files[0]);
});

removeFileBtn.addEventListener('click', (e) => {
  e.stopPropagation();
  clearFile();
});

dropzone.addEventListener('dragover', (e) => {
  e.preventDefault();
  dropzone.classList.add('dragover');
});

dropzone.addEventListener('dragleave', () => {
  dropzone.classList.remove('dragover');
});

dropzone.addEventListener('drop', (e) => {
  e.preventDefault();
  dropzone.classList.remove('dragover');
  if (e.dataTransfer.files.length) setFile(e.dataTransfer.files[0]);
});

function setFile(file) {
  const allowed = ['.pdf', '.docx', '.doc', '.txt'];
  const ext = '.' + file.name.split('.').pop().toLowerCase();
  if (!allowed.includes(ext)) {
    showToast('Please upload a PDF, DOCX, or TXT file.');
    return;
  }
  if (file.size > 10 * 1024 * 1024) {
    showToast('File is too large. Maximum size is 10 MB.');
    return;
  }
  selectedFile = file;
  fileName.textContent = file.name;
  fileSize.textContent = formatSize(file.size);
  dropzoneContent.classList.add('hidden');
  fileSelected.classList.remove('hidden');
  analyzeBtn.disabled = false;
}

function clearFile() {
  selectedFile = null;
  fileInput.value = '';
  dropzoneContent.classList.remove('hidden');
  fileSelected.classList.add('hidden');
  analyzeBtn.disabled = true;
}

function formatSize(bytes) {
  if (bytes < 1024) return bytes + ' B';
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
  return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
}

form.addEventListener('submit', async (e) => {
  e.preventDefault();
  if (!selectedFile) return;

  analyzeBtn.disabled = true;
  btnText.classList.add('hidden');
  btnLoader.classList.remove('hidden');

  const formData = new FormData();
  formData.append('resume', selectedFile);
  formData.append('job_description', document.getElementById('job-description').value);

  try {
    const res = await fetch('/api/analyze', { method: 'POST', body: formData });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || 'Analysis failed.');
    renderResults(data);
  } catch (err) {
    showToast(err.message);
  } finally {
    analyzeBtn.disabled = false;
    btnText.classList.remove('hidden');
    btnLoader.classList.add('hidden');
  }
});

function renderResults(data) {
  emptyState.classList.add('hidden');
  resultsContent.classList.remove('hidden');

  const score = data.overall_score;
  document.getElementById('overall-score').textContent = score;
  document.getElementById('grade-badge').textContent = 'Grade ' + data.grade;

  const ring = document.getElementById('ring-fill');
  const circumference = 2 * Math.PI * 52;
  const offset = circumference - (score / 100) * circumference;
  ring.style.strokeDashoffset = offset;
  ring.style.stroke = scoreColor(score);

  const aiSummary = document.getElementById('ai-summary');
  if (data.ai_insights?.summary) {
    aiSummary.textContent = data.ai_insights.summary;
    aiSummary.classList.remove('hidden');
  } else {
    aiSummary.classList.add('hidden');
  }

  renderMetrics(data.scores);
  renderList('strengths-list', data.strengths);
  renderList('weaknesses-list', data.weaknesses);
  renderList('suggestions-list', data.suggestions);
  renderTags('tech-skills', data.skills.technical);
  renderTags('soft-skills', data.skills.soft);
  renderStats(data.metrics);

  const jobCard = document.getElementById('job-match-card');
  if (data.job_match) {
    jobCard.classList.remove('hidden');
    document.getElementById('job-match-score').textContent = data.job_match.match_percentage + '%';
    renderTags('matched-keywords', data.job_match.matched);
    renderTags('missing-keywords', data.job_match.missing, 'tag-empty', 'No missing keywords — great match!');
  } else {
    jobCard.classList.add('hidden');
  }

  const aiCard = document.getElementById('ai-insights-card');
  if (data.ai_insights) {
    aiCard.classList.remove('hidden');
    renderAiInsights(data.ai_insights);
  } else {
    aiCard.classList.add('hidden');
  }

  resultsContent.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function scoreColor(score) {
  if (score >= 80) return '#22c55e';
  if (score >= 60) return '#f59e0b';
  return '#ef4444';
}

function renderMetrics(scores) {
  const grid = document.getElementById('metrics-grid');
  const items = [
    { key: 'content', label: 'Content Quality' },
    { key: 'formatting', label: 'Formatting' },
    { key: 'ats_compatibility', label: 'ATS Score' },
  ];
  if (scores.job_match !== null && scores.job_match !== undefined) {
    items.push({ key: 'job_match', label: 'Job Match' });
  }

  grid.innerHTML = items.map(item => {
    const val = scores[item.key] ?? 0;
    return `
      <div class="metric-card">
        <div class="metric-value" style="color:${scoreColor(val)}">${val}</div>
        <div class="metric-label">${item.label}</div>
        <div class="metric-bar">
          <div class="metric-bar-fill" style="width:${val}%;background:${scoreColor(val)}"></div>
        </div>
      </div>`;
  }).join('');
}

function renderList(id, items) {
  const el = document.getElementById(id);
  el.innerHTML = (items || []).map(t => `<li>${escapeHtml(t)}</li>`).join('');
}

function renderTags(id, items, emptyClass = 'tag-empty', emptyText = 'None detected') {
  const el = document.getElementById(id);
  if (!items || !items.length) {
    el.innerHTML = `<span class="${emptyClass}">${emptyText}</span>`;
    return;
  }
  el.innerHTML = items.map(t => `<span class="tag">${escapeHtml(t)}</span>`).join('');
}

function renderStats(metrics) {
  const row = document.getElementById('stats-row');
  const items = [
    { label: 'Words', value: metrics.word_count },
    { label: 'Bullet Points', value: metrics.bullet_points },
    { label: 'Quantified', value: metrics.quantified_achievements },
    { label: 'Action Verbs', value: metrics.action_verbs },
  ];
  row.innerHTML = items.map(i => `
    <div class="stat-item">
      <div class="stat-value">${i.value}</div>
      <div class="stat-label">${i.label}</div>
    </div>`).join('');
}

function renderAiInsights(insights) {
  const el = document.getElementById('ai-insights-content');
  const sections = [
    { key: 'ats_tips', title: 'ATS Tips' },
    { key: 'critical_improvements', title: 'Critical Improvements' },
    { key: 'interview_talking_points', title: 'Interview Talking Points' },
  ];

  el.innerHTML = sections
    .filter(s => insights[s.key]?.length)
    .map(s => `
      <div class="ai-section">
        <h4>${s.title}</h4>
        <ul class="insight-list">${insights[s.key].map(t => `<li>${escapeHtml(t)}</li>`).join('')}</ul>
      </div>`).join('');
}

function escapeHtml(text) {
  const div = document.createElement('div');
  div.textContent = text;
  return div.innerHTML;
}

function showToast(message) {
  const existing = document.querySelector('.toast');
  if (existing) existing.remove();
  const toast = document.createElement('div');
  toast.className = 'toast';
  toast.textContent = message;
  document.body.appendChild(toast);
  setTimeout(() => toast.remove(), 4000);
}
