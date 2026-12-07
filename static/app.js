const citySelect = document.getElementById("city");
const searchInput = document.getElementById("search");
const countText = document.getElementById("count");
const jobList = document.getElementById("jobs");

function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = text;
  return div.innerHTML;
}

function formatDate(isoDate) {
  return new Date(isoDate + "T00:00:00").toLocaleDateString("en-IN", { day: "numeric", month: "short" });
}

function showJobs(jobs) {
  jobList.innerHTML = jobs.map(job => `
    <li class="job">
      <span class="date">${formatDate(job.posted_on)}</span>
      <a href="${escapeHtml(job.url)}" target="_blank" rel="noopener">${escapeHtml(job.title)}</a>
      <p>${escapeHtml(job.company)}, ${escapeHtml(job.city)}</p>
      <span class="tag">${escapeHtml(job.experience)}</span>
    </li>
  `).join("");
}

async function loadJobs() {
  const params = new URLSearchParams();
  if (citySelect.value) params.set("city", citySelect.value);
  if (searchInput.value.trim()) params.set("q", searchInput.value.trim());

  try {
    const response = await fetch("/jobs?" + params);
    const data = await response.json();
    countText.textContent = data.count === 0
      ? "No jobs found. Try another city or role."
      : `${data.count} job${data.count === 1 ? "" : "s"}`;
    showJobs(data.jobs);
  } catch (error) {
    countText.textContent = "Could not load jobs. Please refresh the page.";
    jobList.innerHTML = "";
  }
}

async function loadCities() {
  const response = await fetch("/jobs");
  const data = await response.json();
  const cities = [...new Set(data.jobs.map(job => job.city))].sort();
  for (const city of cities) {
    citySelect.add(new Option(city, city));
  }
}

let searchTimer;
searchInput.addEventListener("input", () => {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(loadJobs, 300);
});
citySelect.addEventListener("change", loadJobs);

loadCities().catch(() => {});
loadJobs();
