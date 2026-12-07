const citySelect = document.getElementById("city");
const searchInput = document.getElementById("search");
const countText = document.getElementById("count");
const jobList = document.getElementById("jobs");

let searchTimer;
let currentRequest;

function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = text;
  return div.innerHTML;
}

function formatDate(isoDate) {
  return new Date(isoDate + "T00:00:00").toLocaleDateString("en-IN", { day: "numeric", month: "short" });
}

function showJobs(data) {
  countText.textContent = data.count === 0
    ? "No jobs found. Try another city or role."
    : `${data.count} job${data.count === 1 ? "" : "s"}`;

  jobList.innerHTML = data.jobs.map(job => `
    <li class="job">
      <span class="date">${formatDate(job.posted_on)}</span>
      <a href="${escapeHtml(job.url)}" target="_blank" rel="noopener">${escapeHtml(job.title)}</a>
      <p>${escapeHtml(job.company)}, ${escapeHtml(job.city)}</p>
      <span class="tag">${escapeHtml(job.experience)}</span>
    </li>
  `).join("");
}

function showError() {
  countText.textContent = "Could not load jobs. Please refresh the page.";
  jobList.innerHTML = "";
}

function fillCities(jobs) {
  const cities = [...new Set(jobs.map(job => job.city))].sort();
  for (const city of cities) {
    citySelect.add(new Option(city, city));
  }
}

// Cancels the previous request, so an older, slower response can't overwrite newer results.
async function fetchJobs(params) {
  if (currentRequest) currentRequest.abort();
  currentRequest = new AbortController();

  const query = params.toString();
  const response = await fetch(query ? `/jobs?${query}` : "/jobs", { signal: currentRequest.signal });
  if (!response.ok) throw new Error(`Request failed with status ${response.status}`);
  return response.json();
}

async function loadJobs() {
  const params = new URLSearchParams();
  if (citySelect.value) params.set("city", citySelect.value);
  if (searchInput.value.trim()) params.set("q", searchInput.value.trim());

  try {
    showJobs(await fetchJobs(params));
  } catch (error) {
    if (error.name !== "AbortError") showError();
  }
}

// One request on page load: it fills the city list and shows the full feed.
async function init() {
  try {
    const data = await fetchJobs(new URLSearchParams());
    fillCities(data.jobs);
    showJobs(data);
    citySelect.disabled = false;
    searchInput.disabled = false;
  } catch (error) {
    showError();
  }
}

searchInput.addEventListener("input", () => {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(loadJobs, 300);
});

citySelect.addEventListener("change", () => {
  clearTimeout(searchTimer);
  loadJobs();
});

init();
