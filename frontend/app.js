const API = window.API_BASE || "http://localhost:8000";
const TOKEN_KEY = "hr_token";
const COUNTRY_KEY = "hr_country";

// Helper function for singular/plural text
function pluralize(count, singular, plural = null) {
  if (count === 1) return singular;
  return plural || singular + 's';
}

function countText(count, singular, plural = null) {
  return `${count} ${pluralize(count, singular, plural)}`;
}

const authStatus = document.getElementById("authStatus");
const logoutButton = document.getElementById("logoutButton");
const navLogoutButton = document.getElementById("navLogoutButton");
const navUserLabel = document.getElementById("navUserLabel");
const adminOnlyNodes = Array.from(document.querySelectorAll("[data-role='admin']"));
const managerOnlyNodes = Array.from(document.querySelectorAll("[data-role='manager']"));
const managerSelect = document.getElementById("managerSelect");
const managerProfile = document.getElementById("managerProfile");
const managerTeamSummary = document.getElementById("managerTeamSummary");
const managerTeamList = document.getElementById("managerTeamList");
const managerTeamStatus = document.getElementById("managerTeamStatus");
const managerRefreshButton = document.getElementById("managerRefreshButton");
const managerCallMessage = document.getElementById("managerCallMessage");
const managerCallList = document.getElementById("managerCallList");
const managerCallStatus = document.getElementById("managerCallStatus");
const managerCallButton = document.getElementById("managerCallButton");
const managerCopyMessage = document.getElementById("managerCopyMessage");
const teamCallMessage = document.getElementById("teamCallMessage");
const teamCallList = document.getElementById("teamCallList");
const teamCallStatus = document.getElementById("teamCallStatus");
const teamCallButton = document.getElementById("teamCallButton");
const teamCopyMessage = document.getElementById("teamCopyMessage");
const deductionForm = document.getElementById("deductionForm");
const deductionList = document.getElementById("deductionList");
const deductionStatus = document.getElementById("deductionStatus");
let currentUserRole = "employee";

const getToken = () => localStorage.getItem(TOKEN_KEY);
const setToken = (token) => localStorage.setItem(TOKEN_KEY, token);
const clearToken = () => localStorage.removeItem(TOKEN_KEY);

const getCountry = () => localStorage.getItem(COUNTRY_KEY);
const setCountry = (country) => localStorage.setItem(COUNTRY_KEY, country);

const pages = Array.from(document.querySelectorAll(".page"));
const navLinks = Array.from(document.querySelectorAll(".nav-links a"));
const loginSection = document.getElementById("login");
const countryGate = document.getElementById("countryGate");
const countryGateForm = document.getElementById("countryGateForm");
const countryGateInput = document.getElementById("countryGateInput");
const loginCountry = document.getElementById("loginCountry");
const registerCountry = document.getElementById("registerCountry");
const payrollInstructions = document.getElementById("payrollInstructions");

let currentUserCountry = null;

const removeLoginSection = () => {
  if (loginSection) {
    loginSection.hidden = true;
  }
};

const setAuthenticated = (value) => {
  document.body.classList.toggle("authenticated", value);
  if (loginSection) {
    loginSection.hidden = value;
  }
  if (value) {
    removeLoginSection();
  }
};

const setRoleState = (role) => {
  currentUserRole = role || "employee";
  document.body.classList.remove("role-admin", "role-manager", "role-employee");
  document.body.classList.add(`role-${currentUserRole}`);
  adminOnlyNodes.forEach((node) => {
    node.hidden = currentUserRole !== "admin";
  });
  managerOnlyNodes.forEach((node) => {
    node.hidden = currentUserRole !== "manager";
  });
};

const isAuthenticated = () => Boolean(getToken());

const renderPayrollInstructions = (country) => {
  if (!payrollInstructions) return;
  if (!country) {
    payrollInstructions.innerHTML = "<p class=\"lede\">Select a country to view detailed payroll guidance.</p>";
    return;
  }

  const label = country.trim();
  payrollInstructions.innerHTML = `
    <section>
      <h4>1. Payroll Overview (${label})</h4>
      <ul>
        <li>Payroll in ${label} is the regulated process of calculating wages, statutory deductions, and employer contributions while complying with labor and tax law.</li>
        <li>Common payroll cycles: monthly (standard in many jurisdictions), with bi-weekly/weekly used in hourly sectors; confirm sector-specific norms in ${label}.</li>
        <li>Payment methods: bank transfer is standard; cash or payroll cards may be allowed if permitted by ${label} labor law.</li>
        <li>Official currency: use the legal tender of ${label} for salary, payslips, and statutory filings.</li>
      </ul>
    </section>
    <section>
      <h4>2. Employee Classification</h4>
      <ul>
        <li>Full-time and part-time employees: protected by ${label} labor law; must receive statutory benefits and minimum wage protections.</li>
        <li>Fixed-term/contract employees: payroll handled like employees if under employment contract; verify end-of-term and notice rules.</li>
        <li>Independent contractors/freelancers: generally paid gross without payroll withholding unless ${label} rules mandate withholding tax.</li>
        <li>Interns/trainees: allowances and stipends may be regulated; check ${label} youth employment and education regulations.</li>
      </ul>
    </section>
    <section>
      <h4>3. Salary Structure</h4>
      <ul>
        <li>Gross components: basic salary, fixed allowances (transport, housing, cost-of-living), variable allowances, bonuses, commissions, overtime.</li>
        <li>Mandatory allowances: follow ${label} sectoral agreements or statutory rules if required.</li>
        <li>Optional allowances: taxable unless explicitly exempt under ${label} tax code.</li>
        <li>Minimum wage: comply with national or regional minimum wage rules in ${label}.</li>
        <li>Overtime: calculate using statutory premium rates; confirm eligible employee categories and maximum hours.</li>
      </ul>
    </section>
    <section>
      <h4>4. Statutory Deductions (Employee)</h4>
      <ul>
        <li>Income tax: apply ${label} tax brackets and personal reliefs; use current rates from the ${label} tax authority.</li>
        <li>Social security: employee contribution rate applies to eligible earnings up to statutory caps.</li>
        <li>Pension: mandatory schemes in ${label} may require employee contributions to public or approved private funds.</li>
        <li>Health insurance: statutory health contributions may apply depending on ${label} rules.</li>
        <li>Other deductions: union dues, court orders, and voluntary deductions with written consent.</li>
      </ul>
    </section>
    <section>
      <h4>5. Employer Contributions</h4>
      <ul>
        <li>Employer social security contributions based on gross or capped earnings.</li>
        <li>Employer pension/insurance contributions where mandated in ${label}.</li>
        <li>Payroll-related levies (training funds, payroll tax, or local charges) if applicable.</li>
      </ul>
    </section>
    <section>
      <h4>6. Payroll Calculation Process (Step-by-Step)</h4>
      <ul>
        <li>Step 1: Determine gross pay = basic salary + allowances + overtime + bonuses.</li>
        <li>Step 2: Apply pre-tax exemptions per ${label} rules (if any).</li>
        <li>Step 3: Compute taxable income and apply ${label} tax brackets.</li>
        <li>Step 4: Deduct employee social security, pension, and health contributions.</li>
        <li>Step 5: Net pay = gross pay - total employee deductions.</li>
      </ul>
      <p class="lede">Example (assumptions only): Gross 3,000; employee tax 10%; social security 5%; pension 3%. Net = 3,000 - 300 - 150 - 90 = 2,460. Replace with ${label} rates.</p>
    </section>
    <section>
      <h4>7. Payroll Compliance & Legal Requirements</h4>
      <ul>
        <li>Register as an employer with the ${label} tax authority and social security agency before first payroll.</li>
        <li>Maintain signed employment contracts, ID verification, tax forms, and bank details.</li>
        <li>Keep payroll records and timesheets for the statutory retention period in ${label} (commonly 5-10 years).</li>
      </ul>
    </section>
    <section>
      <h4>8. Payslip Requirements</h4>
      <ul>
        <li>Payslip must show employer name, employee name/ID, pay period, gross pay, itemized deductions, employer contributions (if required), and net pay.</li>
        <li>Format: electronic or paper, as permitted by ${label} law.</li>
        <li>Language: typically the official language(s) of ${label}; bilingual payslips are recommended for multinational teams.</li>
      </ul>
    </section>
    <section>
      <h4>9. Payroll Reporting & Filing</h4>
      <ul>
        <li>Monthly/quarterly filings for income tax and social security with the relevant ${label} agencies.</li>
        <li>Annual reconciliations: provide employee tax statements and submit annual employer returns.</li>
        <li>Late filings can trigger penalties and interest under ${label} tax law.</li>
      </ul>
    </section>
    <section>
      <h4>10. Leave, Absences & Termination Payroll</h4>
      <ul>
        <li>Paid leave: calculate accrual and payout in line with ${label} statutory leave rules.</li>
        <li>Sick leave: follow ${label} eligibility, employer-paid days, and documentation requirements.</li>
        <li>Maternity/paternity: apply statutory payments and employer responsibilities.</li>
        <li>Termination: include notice pay, accrued leave, severance, and statutory end-of-service benefits where required.</li>
      </ul>
    </section>
    <section>
      <h4>11. Payroll Best Practices</h4>
      <ul>
        <li>Implement segregation of duties (data entry, approval, payment release).</li>
        <li>Use payroll checklists and reconcile totals to bank files before release.</li>
        <li>Audit quarterly for compliance with ${label} tax and labor updates.</li>
        <li>Document all changes to salary, allowances, and tax settings.</li>
      </ul>
    </section>
  `;
};

const applyCountrySelection = (value) => {
  const country = value?.trim();
  if (!country) return;
  setCountry(country);
  currentUserCountry = country;
  if (loginCountry) loginCountry.value = country;
  if (registerCountry) registerCountry.value = country;
  renderPayrollInstructions(country);
};

const ensureCountryGate = () => {
  const country = getCountry();
  if (country) {
    applyCountrySelection(country);
    if (countryGate) countryGate.classList.remove("active");
    return;
  }
  if (countryGate) countryGate.classList.add("active");
};

const showPage = (pageId) => {
  pages.forEach((page) => {
    const match = page.id === pageId || page.dataset.page === pageId;
    page.classList.toggle("active", match);
  });
  navLinks.forEach((link) => {
    const target = link.getAttribute("href")?.replace("#", "");
    link.classList.toggle("active", target === pageId);
  });
};

const routeTo = (pageId) => {
  window.location.hash = `#${pageId}`;
  showPage(pageId);
};

const handleRoute = () => {
  ensureCountryGate();
  const target = window.location.hash.replace("#", "") || "login";
  if (target === "login") {
    if (isAuthenticated()) {
      removeLoginSection();
      showPage("dashboard");
      return;
    }
    clearToken();
    setAuthenticated(false);
    setRoleState("employee");
    setNavUserLabel("");
    setAuthStatus("Not signed in", false);
    showPage("login");
    return;
  }
  if (!isAuthenticated() && target !== "login") {
    showPage("login");
    return;
  }
  if (isAuthenticated()) {
    removeLoginSection();
  }
  showPage(target);
};

const originalFetch = window.fetch.bind(window);
window.fetch = (url, options = {}) => {
  if (typeof url === "string" && url.startsWith(API)) {
    const token = getToken();
    if (token) {
      const headers = new Headers(options.headers || {});
      headers.set("Authorization", `Bearer ${token}`);
      return originalFetch(url, { ...options, headers });
    }
  }
  return originalFetch(url, options);
};

const downloadFile = async (url, fallbackName) => {
  const token = getToken();
  const res = await fetch(url, {
    headers: token ? { Authorization: `Bearer ${token}` } : {},
  });
  if (!res.ok) {
    throw new Error("Download failed");
  }
  const blob = await res.blob();
  const name = res.headers.get("Content-Disposition")?.split("filename=")?.[1]?.replace(/"/g, "") || fallbackName;
  const link = document.createElement("a");
  link.href = URL.createObjectURL(blob);
  link.download = name;
  document.body.appendChild(link);
  link.click();
  link.remove();
  URL.revokeObjectURL(link.href);
};

const setAuthStatus = (text, ok) => {
  if (!authStatus) return;
  authStatus.textContent = text;
  authStatus.className = `auth-status${ok ? " ok" : ""}`;
};

const setNavUserLabel = (text) => {
  if (!navUserLabel) return;
  navUserLabel.textContent = text || "";
};

async function refreshSession() {
  const token = getToken();
  if (!token) {
    setAuthStatus("Not signed in", false);
    setAuthenticated(false);
    setRoleState("employee");
    setNavUserLabel("");
    showPage("login");
    return;
  }
  try {
    const res = await fetch(`${API}/auth/me`, {
      headers: { Authorization: `Bearer ${token}` },
    });
    if (!res.ok) {
      clearToken();
      setAuthStatus("Session expired", false);
      setAuthenticated(false);
      setRoleState("employee");
      setNavUserLabel("");
      showPage("login");
      return;
    }
    const data = await res.json();
    setRoleState(data.role || "employee");
    currentUserCountry = data.country || getCountry();
    if (currentUserCountry) {
      applyCountrySelection(currentUserCountry);
    }
    setAuthStatus(`Signed in: ${data.email} (${data.role})`, true);
    setNavUserLabel(`Signed in as ${data.email} (${data.role})`);
    setAuthenticated(true);
    loadAllData();
    handleRoute();
  } catch (err) {
    setAuthStatus("Unable to verify session", false);
    setAuthenticated(false);
    setRoleState("employee");
    setNavUserLabel("");
    showPage("login");
  }
}

function loadAllData() {
  loadSummary();
  loadEmployees();
  loadLeaves();
  loadJobs();
  loadCandidates();
  loadResumeExports();
  loadRecommendations();
  loadPayrolls();
  loadSalaryStructures();
  loadPayrollDeductions();
  loadPayslips();
  loadAttendance();
  loadMyAttendance();
  loadShifts();
  loadAttendanceRules();
  loadHolidays();
  loadOnboarding();
  loadOffboarding();
  loadAssets();
  loadExitInterviews();
  loadFinalSettlements();
  loadReviews();
  loadGoals();
  loadPromotions();
  loadTrainingPrograms();
  loadTrainingEnrollments();
  loadTrainingFeedback();
  loadLearningHistory();
  loadSkills();
  loadEmployeeSkills();
  loadCertifications();
  loadBenefits();
  loadBonusApprovals();
  loadSalaryRevisions();
  loadExpenses();
  loadPolicies();
  loadAcknowledgments();
  loadAuditLogs();
  loadRoles();
  loadPermissions();
  loadRolePermissions();
  loadIntelligenceSummary();
  loadDashboards();
  loadAnalyticsOverview();
  loadAnalyticsPredictions();
  loadTurnoverAnalytics();
  loadHeadcountGrowth();
  loadSalaryCosts();
  loadExpenseAnalytics();
  loadOvertimeAnalytics();
  loadAnalyticsPredictions();
  loadBackupStatus();
  loadCareerChanges();
  loadManagers();
  loadTeamCalls();
  loadComplianceInfrastructure();
  loadLocalizationSettings();
  loadDataGovernance();
  loadScalabilityConfigs();
  loadSecurityHardening();
  loadOrgModeling();
  loadCompensation();
  loadWorkforcePlanning();
  loadDocumentTemplates();
  loadMarketplace();
}

const candidateTemplateLink = document.getElementById("candidateTemplateLink");
if (candidateTemplateLink) {
  candidateTemplateLink.addEventListener("click", async (e) => {
    e.preventDefault();
    await downloadFile(`${API}/recruitment/candidates/template`, "candidates_template.xlsx");
  });
}

const loginForm = document.getElementById("loginForm");
if (loginForm) {
  loginForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const form = new FormData(e.target);
    const payload = Object.fromEntries(form.entries());
    if (!payload.country) {
      const selected = getCountry();
      if (selected) payload.country = selected;
    }
    try {
      const res = await fetch(`${API}/auth/login`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        setAuthStatus(err.detail || "Login failed", false);
        return;
      }
      const data = await res.json();
      setToken(data.access_token);
      removeLoginSection();
      e.target.reset();
      await refreshSession();
      routeTo("dashboard");
    } catch (err) {
      setAuthStatus("Login failed", false);
    }
  });
}

const registerForm = document.getElementById("registerForm");
if (registerForm) {
  registerForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const form = new FormData(e.target);
    const payload = Object.fromEntries(form.entries());
    if (!payload.country) {
      const selected = getCountry();
      if (selected) payload.country = selected;
    }
    if (!payload.country) {
      setAuthStatus("Select a payroll country before registering", false);
      return;
    }
    try {
      const res = await fetch(`${API}/auth/register`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        setAuthStatus(err.detail || "Registration failed", false);
        return;
      }
      setAuthStatus("Account created. You can sign in.", true);
      e.target.reset();
    } catch (err) {
      setAuthStatus("Registration failed", false);
    }
  });
}

const signOut = () => {
  clearToken();
  window.location.reload();
};

if (logoutButton) {
  logoutButton.addEventListener("click", signOut);
}

if (navLogoutButton) {
  navLogoutButton.addEventListener("click", signOut);
}

if (countryGateForm) {
  countryGateForm.addEventListener("submit", (e) => {
    e.preventDefault();
    const form = new FormData(e.target);
    const selected = String(form.get("country") || "").trim();
    if (!selected) return;
    applyCountrySelection(selected);
    if (countryGate) countryGate.classList.remove("active");
    countryGateForm.reset();
  });
}

const templateLinks = {
  templateCompanies: "companies",
  templateFounders: "founders",
  templateDeals: "deals",
  templatePerformance: "performance",
  templateProcess: "process_analysis",
  templateKpis: "kpi_scores",
};

Object.entries(templateLinks).forEach(([elementId, dataset]) => {
  const link = document.getElementById(elementId);
  if (!link) return;
  link.addEventListener("click", async (e) => {
    e.preventDefault();
    await downloadFile(`${API}/intelligence/templates/${dataset}?format=xlsx`, `${dataset}_template.xlsx`);
  });
});

const importErrorsLink = document.getElementById("importErrorsLink");
if (importErrorsLink) {
  importErrorsLink.addEventListener("click", async (e) => {
    e.preventDefault();
    await downloadFile(`${API}/intelligence/import-errors/export`, "intelligence_import_errors.csv");
  });
}

const candidateExportXlsx = document.getElementById("candidateExportXlsx");
if (candidateExportXlsx) {
  candidateExportXlsx.addEventListener("click", async () => {
    await downloadFile(`${API}/recruitment/candidates/export?format=xlsx`, "candidates.xlsx");
  });
}

const candidateExportPdf = document.getElementById("candidateExportPdf");
if (candidateExportPdf) {
  candidateExportPdf.addEventListener("click", async () => {
    await downloadFile(`${API}/recruitment/candidates/export?format=pdf`, "candidates.pdf");
  });
}

const intelligenceExportXlsx = document.getElementById("intelligenceExportXlsx");
if (intelligenceExportXlsx) {
  intelligenceExportXlsx.addEventListener("click", async () => {
    await downloadFile(`${API}/intelligence/export/file?format=xlsx`, "intelligence.xlsx");
  });
}

const intelligenceExportPdf = document.getElementById("intelligenceExportPdf");
if (intelligenceExportPdf) {
  intelligenceExportPdf.addEventListener("click", async () => {
    await downloadFile(`${API}/intelligence/export/file?format=pdf`, "intelligence.pdf");
  });
}

const reportExportCsv = document.getElementById("reportExportCsv");
if (reportExportCsv) {
  reportExportCsv.addEventListener("click", async () => {
    await downloadFile(`${API}/reports/export?format=csv`, "reports.csv");
  });
}

const reportExportXlsx = document.getElementById("reportExportXlsx");
if (reportExportXlsx) {
  reportExportXlsx.addEventListener("click", async () => {
    await downloadFile(`${API}/reports/export?format=xlsx`, "reports.xlsx");
  });
}

const reportExportPdf = document.getElementById("reportExportPdf");
if (reportExportPdf) {
  reportExportPdf.addEventListener("click", async () => {
    await downloadFile(`${API}/reports/export?format=pdf`, "reports.pdf");
  });
}

async function loadSummary() {
  const res = await fetch(`${API}/reports/summary`);
  const data = await res.json();
  const summary = document.getElementById("summary");
  summary.innerHTML = Object.entries(data)
    .map(([k, v]) => `<div class="metric"><div>${k}</div><strong>${v}</strong></div>`)
    .join("");
}

async function loadIntelligenceSummary() {
  const res = await fetch(`${API}/intelligence/summary`);
  const data = await res.json();
  const summary = document.getElementById("intelligenceSummary");
  if (!summary) return;
  summary.innerHTML = [
    { label: "Companies", value: data.companies },
    { label: "Deals made", value: data.deals_made },
    { label: "Avg leadership", value: data.avg_leadership_readiness },
    { label: "Avg health", value: data.avg_overall_health },
  ]
    .map((item) => `<div class="metric"><div>${item.label}</div><strong>${item.value}</strong></div>`)
    .join("");
}

function renderDashboardList(listId, rows, formatter) {
  const list = document.getElementById(listId);
  if (!list) return;
  list.innerHTML = rows.map(formatter).join("");
}

async function loadDashboards() {
  const [ceoRes, opsRes, finRes, hrRes] = await Promise.all([
    fetch(`${API}/intelligence/dashboards/ceo`),
    fetch(`${API}/intelligence/dashboards/ops`),
    fetch(`${API}/intelligence/dashboards/finance`),
    fetch(`${API}/intelligence/dashboards/hr`),
  ]);
  const [ceo, ops, fin, hr] = await Promise.all([
    ceoRes.json(),
    opsRes.json(),
    finRes.json(),
    hrRes.json(),
  ]);

  renderDashboardList("ceoDashboard", ceo, (item) => (
    `<li><strong>${item.company_name}</strong> · ${item.stage_at_pitch || ""} · ` +
    `Leadership ${item.leadership_readiness_score ?? "-"} · Depth ${item.leadership_depth_score ?? "-"} · ` +
    `Health ${item.overall_health_score ?? "-"}</li>`
  ));

  renderDashboardList("opsDashboard", ops, (item) => (
    `<li><strong>${item.company_name}</strong> · ${item.operational_maturity || "-"} · ` +
    `Scale ${item.scalability_readiness || "-"} · Exec risk ${item.execution_risk_score ?? "-"} · ` +
    `Risk ${item.primary_risk || "-"}</li>`
  ));

  renderDashboardList("financeDashboard", fin, (item) => (
    `<li><strong>${item.company_name}</strong> · Valuation ${item.valuation ?? "-"} · ` +
    `Deal ${item.deal_made ? "Yes" : "No"} · Quality ${item.deal_quality_score ?? "-"} · ` +
    `Scale ${item.scaling_readiness_score ?? "-"}</li>`
  ));

  renderDashboardList("hrDashboard", hr, (item) => (
    `<li><strong>${item.company_name}</strong> · Founders ${item.founder_count ?? "-"} · ` +
    `${item.team_gap || "-"} · Depth ${item.leadership_depth_score ?? "-"}</li>`
  ));
}

const analyticsCharts = {};

const renderChart = (id, config) => {
  const canvas = document.getElementById(id);
  if (!canvas || !window.Chart) return;
  if (analyticsCharts[id]) {
    analyticsCharts[id].destroy();
  }
  analyticsCharts[id] = new Chart(canvas, config);
};

async function loadAnalyticsOverview() {
  try {
    const res = await fetch(`${API}/analytics/overview`);
    if (!res.ok) return;
    const data = await res.json();
    const summary = document.getElementById("analyticsSummary");
    if (summary) {
      const cards = [
        { label: "Team size", value: data.team?.employees ?? 0 },
        { label: "Departments", value: data.team?.departments ?? 0 },
        { label: "Open jobs", value: data.hiring?.open_jobs ?? 0 },
        { label: "Candidates", value: data.hiring?.candidates_total ?? 0 },
        { label: "Absence rate", value: `${Math.round((data.attendance?.absence_rate ?? 0) * 100)}%` },
        { label: "Net payroll", value: data.payroll?.net_pay_total ?? 0 },
      ];
      summary.innerHTML = cards
        .map((item) => `<div class="metric"><div>${item.label}</div><strong>${item.value}</strong></div>`)
        .join("");
    }

    const performance = data.performance || {};
    renderChart("analyticsPerformanceChart", {
      type: "bar",
      data: {
        labels: ["Avg rating", "Avg overall", "Avg goal"],
        datasets: [
          {
            label: "Score",
            data: [performance.avg_rating || 0, performance.avg_overall_score || 0, performance.avg_goal_progress || 0],
            backgroundColor: ["#0f4c9a", "#0b3b77", "#1c7c6b"],
          },
        ],
      },
      options: { responsive: true, plugins: { legend: { display: false } } },
    });

    const attendance = data.attendance?.by_status || {};
    renderChart("analyticsAttendanceChart", {
      type: "doughnut",
      data: {
        labels: Object.keys(attendance),
        datasets: [
          {
            data: Object.values(attendance),
            backgroundColor: ["#0f4c9a", "#1c7c6b", "#f59e0b", "#ef4444"],
          },
        ],
      },
      options: { responsive: true, plugins: { legend: { position: "bottom" } } },
    });

    const pipeline = data.hiring?.candidates_by_stage || {};
    renderChart("analyticsHiringChart", {
      type: "bar",
      data: {
        labels: Object.keys(pipeline),
        datasets: [
          {
            label: "Candidates",
            data: Object.values(pipeline),
            backgroundColor: "#2d7bbd",
          },
        ],
      },
      options: { responsive: true, plugins: { legend: { display: false } } },
    });
  } catch (err) {
    // Ignore analytics errors for now
  }
}

async function loadAnalyticsPredictions() {
  try {
    const res = await fetch(`${API}/analytics/predictions`);
    if (!res.ok) return;
    const data = await res.json();
    const predictions = document.getElementById("analyticsPredictions");
    if (predictions) {
      const cards = [
        { label: "Performance baseline", value: data.performance_forecast?.baseline ?? 0 },
        { label: "Next score", value: data.performance_forecast?.next_overall_score ?? 0 },
        { label: "Hiring demand", value: data.hiring_demand?.recommended_hires ?? 0 },
        { label: "Absence risk", value: data.absence_risk?.risk_level ?? "low" },
      ];
      predictions.innerHTML = cards
        .map((item) => `<div class="metric"><div>${item.label}</div><strong>${item.value}</strong></div>`)
        .join("");
    }

    const riskList = document.getElementById("analyticsRisks");
    if (riskList) {
      const risks = data.attrition_risks || [];
      riskList.innerHTML = risks
        .map((item) => {
          const signals = (item.signals || []).join(", ");
          return `<li>${item.name}: ${item.risk_level} (${item.risk_score})${signals ? ` · ${signals}` : ""}</li>`;
        })
        .join("");
    }
  } catch (err) {
    // Ignore analytics errors for now
  }
}

async function loadTurnoverAnalytics() {
  try {
    const res = await fetch(`${API}/analytics/turnover`);
    if (!res.ok) return;
    const data = await res.json();
    
    // Add to analytics summary or create a new section
    const container = document.getElementById("turnoverMetrics");
    if (container) {
      container.innerHTML = `
        <div class="metric-card">
          <h4>Employee Turnover</h4>
          <div class="metric-large">${data.turnover_rate_percent}%</div>
          <div class="metric-detail">
            <span>Total: ${countText(data.total_employees, 'employee')}</span> | 
            <span>Inactive: ${countText(data.inactive_employees, 'employee')}</span>
          </div>
        </div>
      `;
    }
  } catch (err) {
    console.error("Turnover analytics error:", err);
  }
}

async function loadHeadcountGrowth() {
  try {
    const res = await fetch(`${API}/analytics/headcount-growth`);
    if (!res.ok) return;
    const data = await res.json();
    
    const container = document.getElementById("headcountMetrics");
    if (container) {
      container.innerHTML = `
        <div class="metric-card">
          <h4>Headcount Growth</h4>
          <div class="metric-large">${data.projected_growth_rate_percent}%</div>
          <div class="metric-detail">
            <span>Current: ${data.current_headcount}</span> | 
            <span>Projected: ${data.projected_headcount}</span>
          </div>
        </div>
      `;
    }
  } catch (err) {
    console.error("Headcount analytics error:", err);
  }
}

async function loadSalaryCosts() {
  try {
    const res = await fetch(`${API}/analytics/salary-costs`);
    if (!res.ok) return;
    const data = await res.json();
    
    const container = document.getElementById("salaryMetrics");
    if (container) {
      container.innerHTML = `
        <div class="metric-card">
          <h4>Salary Costs</h4>
          <div class="metric-large">${data.total_salary_cost.toLocaleString()}</div>
          <div class="metric-detail">
            <span>Avg: ${data.average_salary.toLocaleString()}</span> | 
            <span>${countText(data.employees_with_salary, 'employee')}</span>
          </div>
        </div>
      `;
    }
  } catch (err) {
    console.error("Salary analytics error:", err);
  }
}

async function loadExpenseAnalytics() {
  try {
    const res = await fetch(`${API}/analytics/expense-analytics`);
    if (!res.ok) return;
    const data = await res.json();
    
    const container = document.getElementById("expenseMetrics");
    if (container) {
      const pendingCount = data.by_status?.pending || 0;
      container.innerHTML = `
        <div class="metric-card">
          <h4>Expense Claims</h4>
          <div class="metric-large">${data.total_amount.toLocaleString()}</div>
          <div class="metric-detail">
            <span>Total: ${countText(data.total_expenses, 'expense')}</span> | 
            <span>Pending: ${pendingCount}</span>
          </div>
        </div>
      `;
    }
  } catch (err) {
    console.error("Expense analytics error:", err);
  }
}

async function loadOvertimeAnalytics() {
  try {
    const res = await fetch(`${API}/analytics/overtime-analysis`);
    if (!res.ok) return;
    const data = await res.json();
    
    const container = document.getElementById("overtimeMetrics");
    if (container) {
      container.innerHTML = `
        <div class="metric-card">
          <h4>Overtime Hours</h4>
          <div class="metric-large">${data.total_overtime_hours.toFixed(1)}</div>
          <div class="metric-detail">
            <span>${countText(data.records_with_overtime, 'record')}</span> | 
            <span>Avg: ${data.average_overtime_per_record.toFixed(1)}h</span>
          </div>
        </div>
      `;
    }
  } catch (err) {
    console.error("Overtime analytics error:", err);
  }
}

const backupStatus = document.getElementById("backupStatus");
const backupRunButton = document.getElementById("backupRunButton");
const backupDownloadButton = document.getElementById("backupDownloadButton");

const setBackupStatus = (msg, type) => {
  if (!backupStatus) return;
  backupStatus.textContent = msg;
  backupStatus.className = `status ${type || ""}`.trim();
};

async function loadBackupStatus() {
  if (!backupStatus) return;
  try {
    const res = await fetch(`${API}/backup/status`);
    if (!res.ok) return;
    const data = await res.json();
    if (!data.supports_backup) {
      setBackupStatus("Backups are available for SQLite only.", "error");
      return;
    }
    const lastRun = data.last_backup_at ? new Date(data.last_backup_at).toLocaleString() : "Not run yet";
    setBackupStatus(`Last backup: ${lastRun}`, "ok");
  } catch (err) {
    setBackupStatus("Unable to load backup status.", "error");
  }
}

if (backupRunButton) {
  backupRunButton.addEventListener("click", async () => {
    setBackupStatus("Running backup...", "");
    try {
      const res = await fetch(`${API}/backup/run`, { method: "POST" });
      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        setBackupStatus(err.detail || "Backup failed.", "error");
        return;
      }
      const data = await res.json();
      setBackupStatus(`Backup created: ${data.filename}`, "ok");
    } catch (err) {
      setBackupStatus("Backup failed.", "error");
    }
  });
}

if (backupDownloadButton) {
  backupDownloadButton.addEventListener("click", async () => {
    try {
      await downloadFile(`${API}/backup/latest`, "hr_system_backup.db");
    } catch (err) {
      setBackupStatus("Download failed.", "error");
    }
  });
}

const intelligenceImportStatus = document.getElementById("intelligenceImportStatus");
const intelligenceImportErrors = document.getElementById("intelligenceImportErrors");
const setIntelligenceImportStatus = (msg, type) => {
  if (!intelligenceImportStatus) return;
  intelligenceImportStatus.textContent = msg;
  intelligenceImportStatus.className = `status ${type || ""}`.trim();
};
const renderIntelligenceImportErrors = (errors) => {
  if (!intelligenceImportErrors) return;
  if (!errors || !errors.length) {
    intelligenceImportErrors.innerHTML = "";
    return;
  }
  intelligenceImportErrors.innerHTML = errors.map(e => `<li>${e}</li>`).join("");
};

const intelligenceImportForm = document.getElementById("intelligenceImportForm");
if (intelligenceImportForm) {
  intelligenceImportForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const form = new FormData(e.target);
    const datasets = [
      "companies",
      "founders",
      "deals",
      "performance",
      "process_analysis",
      "kpi_scores",
    ];
    const errors = [];
    let created = 0;
    let updated = 0;
    let failed = 0;
    setIntelligenceImportStatus("Uploading CSV files...", "");
    renderIntelligenceImportErrors([]);

    for (const dataset of datasets) {
      const file = form.get(dataset);
      if (!file || !file.name) {
        continue;
      }
      const uploadForm = new FormData();
      uploadForm.append("file", file);
      try {
        const res = await fetch(`${API}/intelligence/import/${dataset}`, { method: "POST", body: uploadForm });
        if (!res.ok) {
          const err = await res.json().catch(() => ({}));
          errors.push(`${dataset}: ${err.detail || "Import failed"}`);
          continue;
        }
        const result = await res.json();
        created += result.created || 0;
        updated += result.updated || 0;
        failed += result.failed || 0;
        if (result.errors && result.errors.length) {
          result.errors.forEach((error) => errors.push(`${dataset} row ${error.row}: ${error.message}`));
        }
      } catch (err) {
        errors.push(`${dataset}: Import failed`);
      }
    }

    const status = `Import complete. Created ${created}, updated ${updated}, failed ${failed}.`;
    setIntelligenceImportStatus(status, failed ? "error" : "ok");
    renderIntelligenceImportErrors(errors);
    loadIntelligenceSummary();
    loadDashboards();
  });
}

async function loadEmployees() {
  const res = await fetch(`${API}/employees`);
  const data = await res.json();
  const list = document.getElementById("employeeList");
  list.innerHTML = data
    .map((e) => {
      const payMeta = e.pay_type === "hourly"
        ? `Hourly ${e.hourly_rate || 0}`
        : "Monthly";
      return `<li>${e.first_name} ${e.last_name} (${e.status}) · ${payMeta}</li>`;
    })
    .join("");
}

async function loadOrgChart() {
  const container = document.getElementById("orgChartContainer");
  if (!container) return;
  
  container.innerHTML = "<p>Loading organizational chart...</p>";
  
  try {
    const res = await fetch(`${API}/employees/org-chart`, {
      headers: { Authorization: `Bearer ${getToken()}` },
    });
    
    if (!res.ok) {
      throw new Error("Failed to load org chart");
    }
    
    const data = await res.json();
    
    if (!data.hierarchy || data.hierarchy.length === 0) {
      container.innerHTML = "<p>No organizational structure available.</p>";
      return;
    }
    
    // Render hierarchy tree
    function renderNode(node, level = 0) {
      const indent = level * 24;
      const statusBadge = node.status === "active" 
        ? '<span class="badge badge-success">Active</span>' 
        : '<span class="badge badge-warning">' + node.status + '</span>';
      
      let html = `
        <div class="org-node" style="margin-left: ${indent}px;">
          <div class="org-node-content">
            <strong>${node.name}</strong> ${statusBadge}
            <br>
            <small>${node.position} • ${node.department}</small>
          </div>
        </div>
      `;
      
      if (node.children && node.children.length > 0) {
        for (const child of node.children) {
          html += renderNode(child, level + 1);
        }
      }
      
      return html;
    }
    
    let chartHTML = `
      <div class="org-chart-header">
        <h4>Company Structure</h4>
        <div class="org-stats">
          <span><strong>${countText(data.total_employees, 'Employee')}</strong></span>
          <span><strong>${countText(data.total_departments, 'Department')}</strong></span>
        </div>
      </div>
      <div class="org-chart-tree">
    `;
    
    for (const root of data.hierarchy) {
      chartHTML += renderNode(root);
    }
    
    chartHTML += "</div>";
    container.innerHTML = chartHTML;
  } catch (err) {
    console.error("Org chart error:", err);
    container.innerHTML = '<p class="error">Failed to load organizational chart.</p>';
  }
}

// Initialize org chart button
const loadOrgChartButton = document.getElementById("loadOrgChartButton");
if (loadOrgChartButton) {
  loadOrgChartButton.addEventListener("click", loadOrgChart);
}

let managerCache = {
  employees: [],
  managers: [],
  goals: [],
  reviews: [],
  reportCounts: new Map(),
};

const escapeHtml = (value) =>
  String(value ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/\"/g, "&quot;")
    .replace(/'/g, "&#39;");

const clamp = (value, min, max) => Math.min(max, Math.max(min, value));

const formatPercent = (value) => `${Math.round(clamp(value, 0, 100))}%`;

const setManagerStatus = (text, state) => {
  if (!managerTeamStatus) return;
  managerTeamStatus.textContent = text;
  managerTeamStatus.className = `status${state ? ` ${state}` : ""}`;
};

const setManagerCallStatus = (text, state) => {
  if (!managerCallStatus) return;
  managerCallStatus.textContent = text;
  managerCallStatus.className = `status${state ? ` ${state}` : ""}`;
};

const buildManagerIndex = (employees, departments = []) => {
  const reportCounts = new Map();
  employees.forEach((employee) => {
    if (!employee.manager_id) return;
    reportCounts.set(employee.manager_id, (reportCounts.get(employee.manager_id) || 0) + 1);
  });

  const managerIds = new Set(reportCounts.keys());
  departments.forEach((dept) => {
    if (dept.manager_id) {
      managerIds.add(dept.manager_id);
    }
  });

  const managers = employees
    .filter((employee) => managerIds.has(employee.id))
    .sort((a, b) => `${a.first_name} ${a.last_name}`.localeCompare(`${b.first_name} ${b.last_name}`));

  return { managers, reportCounts };
};

const buildTeamProgress = (team, goals, reviews) => {
  const goalBuckets = new Map();
  goals.forEach((goal) => {
    const bucket = goalBuckets.get(goal.employee_id) || { sum: 0, count: 0 };
    if (goal.progress !== null && goal.progress !== undefined) {
      bucket.sum += Number(goal.progress);
      bucket.count += 1;
    }
    goalBuckets.set(goal.employee_id, bucket);
  });

  const reviewBuckets = new Map();
  reviews.forEach((review) => {
    const bucket = reviewBuckets.get(review.employee_id) || {
      goalSum: 0,
      goalCount: 0,
      overallSum: 0,
      overallCount: 0,
      ratingSum: 0,
      ratingCount: 0,
    };
    if (review.goal_progress !== null && review.goal_progress !== undefined) {
      bucket.goalSum += Number(review.goal_progress);
      bucket.goalCount += 1;
    }
    if (review.overall_score !== null && review.overall_score !== undefined) {
      bucket.overallSum += Number(review.overall_score);
      bucket.overallCount += 1;
    }
    if (review.rating !== null && review.rating !== undefined) {
      bucket.ratingSum += Number(review.rating);
      bucket.ratingCount += 1;
    }
    reviewBuckets.set(review.employee_id, bucket);
  });

  const members = team.map((employee) => {
    const goalBucket = goalBuckets.get(employee.id);
    const reviewBucket = reviewBuckets.get(employee.id);
    const goalAvg = goalBucket && goalBucket.count ? goalBucket.sum / goalBucket.count : null;
    const reviewGoalAvg = reviewBucket && reviewBucket.goalCount ? reviewBucket.goalSum / reviewBucket.goalCount : null;
    const overallAvg = reviewBucket && reviewBucket.overallCount ? reviewBucket.overallSum / reviewBucket.overallCount : null;
    const ratingAvg = reviewBucket && reviewBucket.ratingCount ? reviewBucket.ratingSum / reviewBucket.ratingCount : null;

    const parts = [];
    if (Number.isFinite(goalAvg)) parts.push(goalAvg);
    if (Number.isFinite(reviewGoalAvg)) parts.push(reviewGoalAvg);
    if (Number.isFinite(overallAvg)) parts.push(overallAvg * 10);
    const progress = parts.length ? Math.round(parts.reduce((sum, value) => sum + value, 0) / parts.length) : 0;

    return {
      id: employee.id,
      name: `${employee.first_name} ${employee.last_name}`,
      email: employee.email,
      phone: employee.phone,
      progress,
      goalAvg,
      overallAvg,
      ratingAvg,
      status: employee.status,
    };
  });

  const progressValues = members.map((member) => member.progress);
  const avgProgress = progressValues.length
    ? Math.round(progressValues.reduce((sum, value) => sum + value, 0) / progressValues.length)
    : 0;

  const overallValues = members
    .map((member) => member.overallAvg)
    .filter((value) => Number.isFinite(value));
  const avgOverall = overallValues.length
    ? overallValues.reduce((sum, value) => sum + value, 0) / overallValues.length
    : null;

  return {
    members,
    summary: {
      teamSize: members.length,
      avgProgress,
      avgOverall,
    },
  };
};

const renderManagerDetails = (managerId) => {
  if (!managerProfile || !managerTeamList || !managerTeamSummary) return;
  const manager = managerCache.managers.find((item) => item.id === managerId);
  if (!manager) return;

  const team = managerCache.employees.filter((employee) => employee.manager_id === managerId);
  const teamData = buildTeamProgress(team, managerCache.goals, managerCache.reviews);
  const reportCount = managerCache.reportCounts.get(managerId) || 0;

  const actions = [
    manager.email ? `<a class="button ghost" href="mailto:${escapeHtml(manager.email)}">Email</a>` : "",
    manager.phone ? `<a class="button ghost" href="tel:${escapeHtml(manager.phone)}">Call</a>` : "",
  ]
    .filter(Boolean)
    .join("");

  managerProfile.innerHTML = `
    <h4>${escapeHtml(manager.first_name)} ${escapeHtml(manager.last_name)}</h4>
    <div class="team-meta">
      <span>${escapeHtml(manager.email || "No email on file")}</span>
      <span>${escapeHtml(manager.phone || "No phone on file")}</span>
    </div>
    <div class="team-meta">
      <span>Direct reports</span>
      <strong>${reportCount}</strong>
    </div>
    <div class="manager-actions">${actions || ""}</div>
  `;

  managerTeamSummary.innerHTML = [
    { label: "Team size", value: teamData.summary.teamSize },
    { label: "Avg progress", value: formatPercent(teamData.summary.avgProgress) },
    { label: "Avg score", value: teamData.summary.avgOverall ? teamData.summary.avgOverall.toFixed(1) : "-" },
  ]
    .map((item) => `<div class="metric"><div>${item.label}</div><strong>${item.value}</strong></div>`)
    .join("");

  if (!teamData.members.length) {
    managerTeamList.innerHTML = "<li>No direct reports yet.</li>";
    return;
  }

  managerTeamList.innerHTML = teamData.members
    .map((member) => {
      const metaParts = [
        Number.isFinite(member.goalAvg) ? `Goals ${Math.round(member.goalAvg)}%` : "Goals -",
        Number.isFinite(member.overallAvg) ? `Overall ${member.overallAvg.toFixed(1)}/10` : "Overall -",
        member.status ? escapeHtml(member.status) : "",
      ]
        .filter(Boolean)
        .join(" · ");

      return `
        <li class="team-item">
          <h4>${escapeHtml(member.name)}</h4>
          <div class="team-meta">
            <span>${metaParts}</span>
            <span>${formatPercent(member.progress)}</span>
          </div>
          <div class="progress-track">
            <div class="progress-fill" style="width: ${formatPercent(member.progress)}"></div>
          </div>
        </li>
      `;
    })
    .join("");
};

const renderManagerCallList = () => {
  if (!managerCallList) return;
  const managers = managerCache.managers || [];
  if (!managers.length) {
    managerCallList.innerHTML = "<li>No managers available to call.</li>";
    setManagerCallStatus("No managers found.", "");
    return;
  }

  const withPhones = managers.filter((manager) => manager.phone);
  const withoutPhones = managers.filter((manager) => !manager.phone);
  const summary = `${withPhones.length} with phone · ${withoutPhones.length} missing phone`;
  setManagerCallStatus(summary, withoutPhones.length ? "" : "ok");

  managerCallList.innerHTML = managers
    .map((manager) => {
      const name = `${escapeHtml(manager.first_name)} ${escapeHtml(manager.last_name)}`;
      if (!manager.phone) {
        return `<li class="team-item"><h4>${name}</h4><div class="team-meta"><span>No phone number on file</span></div></li>`;
      }
      return `
        <li class="team-item">
          <h4>${name}</h4>
          <div class="team-meta">
            <span>${escapeHtml(manager.phone)}</span>
            <a class="button ghost" href="tel:${escapeHtml(manager.phone)}">Call</a>
          </div>
        </li>
      `;
    })
    .join("");
};

const setTeamCallStatus = (text, state) => {
  if (!teamCallStatus) return;
  teamCallStatus.textContent = text;
  teamCallStatus.className = `status${state ? ` ${state}` : ""}`;
};

const renderTeamCallList = (employees = []) => {
  if (!teamCallList) return;
  if (!employees.length) {
    teamCallList.innerHTML = "<li>No team members available.</li>";
    setTeamCallStatus("No team members found.", "");
    return;
  }

  const withPhones = employees.filter((employee) => employee.phone);
  const withoutPhones = employees.filter((employee) => !employee.phone);
  const summary = `${withPhones.length} with phone · ${withoutPhones.length} missing phone`;
  setTeamCallStatus(summary, withoutPhones.length ? "" : "ok");

  teamCallList.innerHTML = employees
    .map((employee) => {
      const name = `${escapeHtml(employee.first_name)} ${escapeHtml(employee.last_name)}`;
      if (!employee.phone) {
        return `<li class="team-item"><h4>${name}</h4><div class="team-meta"><span>No phone number on file</span></div></li>`;
      }
      return `
        <li class="team-item">
          <h4>${name}</h4>
          <div class="team-meta">
            <span>${escapeHtml(employee.phone)}</span>
            <a class="button ghost" href="tel:${escapeHtml(employee.phone)}">Call</a>
          </div>
        </li>
      `;
    })
    .join("");
};

async function loadTeamCalls() {
  if (currentUserRole !== "manager") {
    if (teamCallList) teamCallList.innerHTML = "";
    if (teamCallStatus) teamCallStatus.textContent = "";
    return;
  }
  if (!teamCallList || !teamCallStatus) return;

  setTeamCallStatus("Loading your team...", "");
  try {
    const res = await fetch(`${API}/employees`);
    if (!res.ok) throw new Error("Unable to load employees");
    const employees = await res.json();
    renderTeamCallList(employees);
  } catch (err) {
    setTeamCallStatus("Unable to load team members.", "error");
  }
}

async function loadManagers() {
  if (currentUserRole !== "admin") {
    if (managerSelect) managerSelect.innerHTML = "";
    if (managerProfile) managerProfile.innerHTML = "";
    if (managerTeamList) managerTeamList.innerHTML = "";
    if (managerTeamSummary) managerTeamSummary.innerHTML = "";
    if (managerTeamStatus) managerTeamStatus.textContent = "";
    if (managerCallList) managerCallList.innerHTML = "";
    if (managerCallStatus) managerCallStatus.textContent = "";
    return;
  }
  if (!managerSelect || !managerProfile || !managerTeamList || !managerTeamSummary || !managerTeamStatus) return;

  setManagerStatus("Loading managers...", "");
  try {
    const [employeesRes, reviewsRes, goalsRes, departmentsRes] = await Promise.all([
      fetch(`${API}/employees`),
      fetch(`${API}/performance/reviews`),
      fetch(`${API}/performance/goals`),
      fetch(`${API}/employees/departments`),
    ]);

    if (!employeesRes.ok) throw new Error("Unable to load employees");
    const employees = await employeesRes.json();
    const reviews = reviewsRes.ok ? await reviewsRes.json() : [];
    const goals = goalsRes.ok ? await goalsRes.json() : [];
    const departments = departmentsRes.ok ? await departmentsRes.json() : [];

    const { managers, reportCounts } = buildManagerIndex(employees, departments);
    managerCache = { employees, managers, goals, reviews, reportCounts };

    if (!managers.length) {
      managerSelect.innerHTML = "<option value=\"\">No managers found</option>";
      managerProfile.innerHTML = "";
      managerTeamSummary.innerHTML = "";
      managerTeamList.innerHTML = "";
      setManagerStatus("No managers found.", "");
      return;
    }

    const previous = managerSelect.value;
    managerSelect.innerHTML = managers
      .map((manager) => `<option value="${manager.id}">${escapeHtml(manager.first_name)} ${escapeHtml(manager.last_name)}</option>`)
      .join("");

    if (previous && managers.some((manager) => String(manager.id) === String(previous))) {
      managerSelect.value = previous;
    } else {
      managerSelect.value = String(managers[0].id);
    }

    renderManagerDetails(Number(managerSelect.value));
    renderManagerCallList();
    setManagerStatus("", "");
  } catch (err) {
    setManagerStatus("Unable to load manager data.", "error");
    setManagerCallStatus("Unable to load call list.", "error");
  }
}

if (managerSelect) {
  managerSelect.addEventListener("change", () => {
    const selected = Number(managerSelect.value);
    if (Number.isFinite(selected)) {
      renderManagerDetails(selected);
    }
  });
}

if (managerRefreshButton) {
  managerRefreshButton.addEventListener("click", () => {
    loadManagers();
  });
}

if (managerCallButton) {
  managerCallButton.addEventListener("click", async () => {
    if (currentUserRole !== "admin") return;
    if (!managerCache.managers.length) {
      await loadManagers();
      return;
    }
    renderManagerCallList();
  });
}

if (managerCopyMessage) {
  managerCopyMessage.addEventListener("click", async () => {
    if (!managerCallMessage) return;
    const text = managerCallMessage.value.trim();
    if (!text) {
      setManagerCallStatus("Add a meeting message first.", "error");
      return;
    }
    try {
      if (navigator.clipboard?.writeText) {
        await navigator.clipboard.writeText(text);
        setManagerCallStatus("Meeting message copied.", "ok");
        return;
      }
    } catch (err) {
      // Fall through to manual copy.
    }
    managerCallMessage.focus();
    managerCallMessage.select();
    setManagerCallStatus("Select and copy the message manually.", "");
  });
}

if (teamCallButton) {
  teamCallButton.addEventListener("click", async () => {
    if (currentUserRole !== "manager") return;
    await loadTeamCalls();
  });
}

if (teamCopyMessage) {
  teamCopyMessage.addEventListener("click", async () => {
    if (!teamCallMessage) return;
    const text = teamCallMessage.value.trim();
    if (!text) {
      setTeamCallStatus("Add a meeting message first.", "error");
      return;
    }
    try {
      if (navigator.clipboard?.writeText) {
        await navigator.clipboard.writeText(text);
        setTeamCallStatus("Meeting message copied.", "ok");
        return;
      }
    } catch (err) {
      // Fall through to manual copy.
    }
    teamCallMessage.focus();
    teamCallMessage.select();
    setTeamCallStatus("Select and copy the message manually.", "");
  });
}

async function loadCareerChanges() {
  const res = await fetch(`${API}/employees/career-changes`);
  const data = await res.json();
  const list = document.getElementById("careerChangeList");
  if (!list) return;
  list.innerHTML = data
    .map((item) => {
      const target = [
        item.target_department_id ? `Dept ${item.target_department_id}` : "",
        item.target_position_id ? `Position ${item.target_position_id}` : "",
      ]
        .filter(Boolean)
        .join(" · ");
      const status = item.status || "pending";
      const actions = currentUserRole !== "employee"
        ? ` <button class="button ghost" data-action="approve" data-id="${item.id}">Approve</button>` +
          ` <button class="button ghost" data-action="reject" data-id="${item.id}">Reject</button>`
        : "";
      return `<li>Employee ${item.employee_id}: ${target || "No target"} · ${status}${actions}</li>`;
    })
    .join("");
}

async function loadLeaves() {
  const res = await fetch(`${API}/leave/requests`);
  const data = await res.json();
  const list = document.getElementById("leaveList");
  list.innerHTML = data.map(l => `<li>Employee ${l.employee_id}: ${l.start_date} → ${l.end_date} (${l.status})</li>`).join("");
}

async function loadJobs() {
  const res = await fetch(`${API}/recruitment/job-postings`);
  const data = await res.json();
  const list = document.getElementById("jobList");
  list.innerHTML = data.map(j => `<li>${j.title} (${j.status})</li>`).join("");
}

async function loadCandidates() {
  const res = await fetch(`${API}/recruitment/candidates`);
  const data = await res.json();
  const list = document.getElementById("candidateList");
  list.innerHTML = data
    .map(c => `<li>#${c.id} ${c.first_name} ${c.last_name} · ${c.email} (${c.stage})</li>`)
    .join("");
}

async function loadResumeExports() {
  const res = await fetch(`${API}/recruitment/resume-exports`);
  const data = await res.json();
  const list = document.getElementById("resumeExportList");
  list.innerHTML = data
    .map(e => `<li>Candidate ${e.candidate_id}: ${e.format} - ${e.file_url || "(pending)"}</li>`)
    .join("");
}

async function loadRecommendations() {
  const res = await fetch(`${API}/recruitment/recommendations`);
  const data = await res.json();
  const list = document.getElementById("recommendationList");
  list.innerHTML = data
    .map(r => `<li>Candidate ${r.candidate_id}: ${r.score} - ${r.summary || ""}</li>`)
    .join("");
}

async function loadPayrolls() {
  const res = await fetch(`${API}/payroll/runs`);
  const data = await res.json();
  const list = document.getElementById("payrollList");
  list.innerHTML = data.map(p => `<li>${p.period_start} → ${p.period_end} (${p.status})</li>`).join("");
}

let deductionEditingId = null;

const setDeductionStatus = (text, state) => {
  if (!deductionStatus) return;
  deductionStatus.textContent = text || "";
  deductionStatus.className = `status${state ? ` ${state}` : ""}`;
};

async function loadSalaryStructures() {
  const res = await fetch(`${API}/payroll/salary-structures`);
  const data = await res.json();
  const list = document.getElementById("salaryStructureList");
  list.innerHTML = data.map(s => `<li>Employee ${s.employee_id}: ${s.basic_salary}</li>`).join("");
}

async function loadPayrollDeductions() {
  const res = await fetch(`${API}/payroll/deductions`);
  const data = await res.json();
  const list = document.getElementById("deductionList");
  if (!list) return;
  const canEdit = currentUserRole === "admin" || currentUserRole === "manager";
  list.innerHTML = data
    .map((d) => {
      const target = d.employee_id ? `Employee ${d.employee_id}` : "All employees";
      const notes = d.notes ? ` · ${d.notes}` : "";
      const actions = canEdit
        ? ` <button class="button ghost" data-action="edit" data-id="${d.id}">Edit</button>` +
          ` <button class="button ghost" data-action="delete" data-id="${d.id}">Delete</button>`
        : "";
      return `
        <li>
          ${target}: ${d.name} = ${d.calculated_amount} (${d.formula})${notes}${actions}
        </li>
      `;
    })
    .join("");
}

async function loadPayslips() {
  const res = await fetch(`${API}/payroll/payslips`);
  const data = await res.json();
  const list = document.getElementById("payslipList");
  list.innerHTML = data.map(p => `<li>Item ${p.payroll_item_id}: ${p.file_url || ""}</li>`).join("");
}

async function loadAttendance() {
  const res = await fetch(`${API}/attendance/records`);
  const data = await res.json();
  const list = document.getElementById("attendanceList");
  list.innerHTML = data.map(a => `<li>Employee ${a.employee_id}: ${a.date} (${a.status})</li>`).join("");
}

async function loadMyAttendance() {
  const container = document.getElementById("myAttendanceList");
  if (!container) return;
  
  container.innerHTML = "<p>Loading...</p>";
  
  try {
    const res = await fetch(`${API}/attendance/my-attendance`, {
      headers: { Authorization: `Bearer ${getToken()}` },
    });
    
    if (!res.ok) {
      throw new Error("Failed to load attendance");
    }
    
    const data = await res.json();
    
    if (!data.records || data.records.length === 0) {
      container.innerHTML = "<p>No attendance records found.</p>";
      return;
    }
    
    container.innerHTML = data.records
      .map((record) => {
        const locationBadge = record.location_verified
          ? '<span class="badge badge-success">GPS Verified</span>'
          : "";
        
        return `
          <div class="attendance-record">
            <div class="attendance-date">${record.date}</div>
            <div class="attendance-details">
              <span><strong>In:</strong> ${record.clock_in || "N/A"}</span>
              <span><strong>Out:</strong> ${record.clock_out || "N/A"}</span>
              ${record.overtime_hours > 0 ? `<span><strong>OT:</strong> ${record.overtime_hours}h</span>` : ""}
              ${locationBadge}
            </div>
          </div>
        `;
      })
      .join("");
  } catch (err) {
    console.error("Error loading attendance:", err);
    container.innerHTML = '<p class="error">Failed to load attendance records.</p>';
  }
}

async function clockIn() {
  const status = document.getElementById("clockStatus");
  const useGps = document.getElementById("useGpsCheckbox").checked;
  
  status.textContent = "Clocking in...";
  
  let latitude = null;
  let longitude = null;
  
  if (useGps && navigator.geolocation) {
    try {
      const position = await new Promise((resolve, reject) => {
        navigator.geolocation.getCurrentPosition(resolve, reject, {
          enableHighAccuracy: true,
          timeout: 10000,
        });
      });
      latitude = position.coords.latitude;
      longitude = position.coords.longitude;
    } catch (err) {
      console.warn("GPS error:", err);
      status.textContent = "GPS unavailable, clocking in without location...";
    }
  }
  
  try {
    let url = `${API}/attendance/clock-in`;
    if (latitude && longitude) {
      url += `?latitude=${latitude}&longitude=${longitude}`;
    }
    
    const res = await fetch(url, {
      method: "POST",
      headers: { Authorization: `Bearer ${getToken()}` },
    });
    
    const data = await res.json();
    
    if (!res.ok) {
      status.textContent = `Error: ${data.detail || "Failed to clock in"}`;
      status.className = "status error";
      return;
    }
    
    status.textContent = `✓ Clocked in at ${data.attendance.clock_in}${data.attendance.location_verified ? " (GPS verified)" : ""}`;
    status.className = "status success";
    
    loadMyAttendance();
  } catch (err) {
    console.error("Clock in error:", err);
    status.textContent = "Failed to clock in. Please try again.";
    status.className = "status error";
  }
}

async function clockOut() {
  const status = document.getElementById("clockStatus");
  
  status.textContent = "Clocking out...";
  
  try {
    const res = await fetch(`${API}/attendance/clock-out`, {
      method: "POST",
      headers: { Authorization: `Bearer ${getToken()}` },
    });
    
    const data = await res.json();
    
    if (!res.ok) {
      status.textContent = `Error: ${data.detail || "Failed to clock out"}`;
      status.className = "status error";
      return;
    }
    
    const overtime = data.attendance.overtime_hours > 0 
      ? ` (${data.attendance.overtime_hours}h overtime)`
      : "";
    
    status.textContent = `✓ Clocked out at ${data.attendance.clock_out}${overtime}`;
    status.className = "status success";
    
    loadMyAttendance();
  } catch (err) {
    console.error("Clock out error:", err);
    status.textContent = "Failed to clock out. Please try again.";
    status.className = "status error";
  }
}

// Initialize clock in/out buttons
const clockInButton = document.getElementById("clockInButton");
const clockOutButton = document.getElementById("clockOutButton");

if (clockInButton) {
  clockInButton.addEventListener("click", clockIn);
}

if (clockOutButton) {
  clockOutButton.addEventListener("click", clockOut);
}

async function loadShifts() {
  const res = await fetch(`${API}/attendance/shifts`);
  const data = await res.json();
  const list = document.getElementById("shiftList");
  list.innerHTML = data.map(s => `<li>${s.name}: ${s.start_time}-${s.end_time}</li>`).join("");
}

async function loadAttendanceRules() {
  const res = await fetch(`${API}/attendance/rules`);
  const data = await res.json();
  const list = document.getElementById("attendanceRuleList");
  list.innerHTML = data.map(r => `<li>Late ${r.late_threshold_minutes} min, Early ${r.early_threshold_minutes} min</li>`).join("");
}

async function loadHolidays() {
  const res = await fetch(`${API}/attendance/holidays`);
  const data = await res.json();
  const list = document.getElementById("holidayList");
  list.innerHTML = data.map(h => `<li>${h.date}: ${h.name}</li>`).join("");
}

async function loadOnboarding() {
  const res = await fetch(`${API}/onboarding/tasks`);
  const data = await res.json();
  const list = document.getElementById("onboardingList");
  list.innerHTML = data.map(t => `<li>Employee ${t.employee_id}: ${t.title}</li>`).join("");
}

async function loadOffboarding() {
  const res = await fetch(`${API}/offboarding/tasks`);
  const data = await res.json();
  const list = document.getElementById("offboardingList");
  list.innerHTML = data.map(t => `<li>Employee ${t.employee_id}: ${t.title}</li>`).join("");
}

async function loadAssets() {
  const res = await fetch(`${API}/offboarding/assets`);
  const data = await res.json();
  const list = document.getElementById("assetList");
  list.innerHTML = data.map(a => `<li>Employee ${a.employee_id}: ${a.asset_name}</li>`).join("");
}

async function loadExitInterviews() {
  const res = await fetch(`${API}/offboarding/exit-interviews`);
  const data = await res.json();
  const list = document.getElementById("exitInterviewList");
  list.innerHTML = data.map(i => `<li>Employee ${i.employee_id}: ${i.interview_date || ""}</li>`).join("");
}

async function loadFinalSettlements() {
  const res = await fetch(`${API}/offboarding/final-settlements`);
  const data = await res.json();
  const list = document.getElementById("finalSettlementList");
  list.innerHTML = data.map(s => `<li>Employee ${s.employee_id}: ${s.amount}</li>`).join("");
}

async function loadReviews() {
  const res = await fetch(`${API}/performance/reviews`);
  const data = await res.json();
  const list = document.getElementById("reviewList");
  list.innerHTML = data
    .map((r) => {
      const rating = r.rating ? `Rating ${r.rating}/10` : "";
      const goals = r.goal_progress !== null && r.goal_progress !== undefined ? `Goals ${r.goal_progress}%` : "";
      const autoScore = r.overall_score !== null && r.overall_score !== undefined ? `Auto ${r.overall_score}/10` : "";
      const notes = [r.manager_feedback, r.self_feedback].filter(Boolean).join(" | ");
      return `<li>Employee ${r.employee_id}: ${r.period} ${[rating, goals, autoScore].filter(Boolean).join(" · ")}${notes ? ` · ${notes}` : ""}</li>`;
    })
    .join("");
}

async function loadGoals() {
  const res = await fetch(`${API}/performance/goals`);
  const data = await res.json();
  const list = document.getElementById("goalList");
  list.innerHTML = data.map(g => `<li>Employee ${g.employee_id}: ${g.title}</li>`).join("");
}

async function loadPromotions() {
  const res = await fetch(`${API}/performance/promotions`);
  const data = await res.json();
  const list = document.getElementById("promotionList");
  list.innerHTML = data.map(p => `<li>Employee ${p.employee_id}: ${p.recommended_title || ""}</li>`).join("");
}

async function loadTrainingPrograms() {
  const res = await fetch(`${API}/training/programs`);
  const data = await res.json();
  const list = document.getElementById("trainingProgramList");
  list.innerHTML = data.map(t => `<li>${t.name}</li>`).join("");
}

async function loadTrainingEnrollments() {
  const res = await fetch(`${API}/training/enrollments`);
  const data = await res.json();
  const list = document.getElementById("trainingEnrollmentList");
  list.innerHTML = data.map(e => `<li>Employee ${e.employee_id}: Program ${e.training_program_id}</li>`).join("");
}

async function loadTrainingFeedback() {
  const res = await fetch(`${API}/training/feedback`);
  const data = await res.json();
  const list = document.getElementById("trainingFeedbackList");
  list.innerHTML = data.map(f => `<li>Program ${f.training_program_id}: ${f.rating || ""}</li>`).join("");
}

async function loadLearningHistory() {
  const res = await fetch(`${API}/training/learning-history`);
  const data = await res.json();
  const list = document.getElementById("learningHistoryList");
  list.innerHTML = data.map(h => `<li>Employee ${h.employee_id}: ${h.status}</li>`).join("");
}

async function loadSkills() {
  const res = await fetch(`${API}/training/skills`);
  const data = await res.json();
  const list = document.getElementById("skillList");
  list.innerHTML = data.map(s => `<li>${s.name}</li>`).join("");
}

async function loadEmployeeSkills() {
  const res = await fetch(`${API}/training/employee-skills`);
  const data = await res.json();
  const list = document.getElementById("employeeSkillList");
  list.innerHTML = data
    .map((s) => {
      const rating = s.rating ? `Rating ${s.rating}/10` : "";
      const level = s.level ? `Level ${s.level}` : "";
      const assessed = s.assessed_at ? `Assessed ${s.assessed_at}` : "";
      const assessor = s.assessed_by ? `By ${s.assessed_by}` : "";
      const meta = [level, rating, assessed, assessor].filter(Boolean).join(" · ");
      return `<li>Employee ${s.employee_id}: Skill ${s.skill_id}${meta ? ` · ${meta}` : ""}</li>`;
    })
    .join("");
}

async function loadCertifications() {
  const res = await fetch(`${API}/training/certifications`);
  const data = await res.json();
  const list = document.getElementById("certificationList");
  list.innerHTML = data.map(c => `<li>Employee ${c.employee_id}: ${c.name}</li>`).join("");
}

async function loadBenefits() {
  const res = await fetch(`${API}/benefits`);
  const data = await res.json();
  const list = document.getElementById("benefitList");
  list.innerHTML = data.map(b => `<li>${b.name}</li>`).join("");
}

async function loadBonusApprovals() {
  const res = await fetch(`${API}/benefits/bonus-approvals`);
  const data = await res.json();
  const list = document.getElementById("bonusApprovalList");
  list.innerHTML = data.map(b => `<li>Employee ${b.employee_id}: ${b.amount}</li>`).join("");
}

async function loadSalaryRevisions() {
  const res = await fetch(`${API}/benefits/salary-revisions`);
  const data = await res.json();
  const list = document.getElementById("salaryRevisionList");
  list.innerHTML = data.map(r => `<li>Employee ${r.employee_id}: ${r.new_salary}</li>`).join("");
}

async function loadExpenses() {
  const status = document.getElementById("expenseStatus");
  status.textContent = "Loading expenses...";
  try {
    const res = await fetch(`${API}/expenses`, {
      headers: { Authorization: `Bearer ${getToken()}` },
    });
    const data = await res.json();
    const list = document.getElementById("expenseList");
    if (!data || data.length === 0) {
      list.innerHTML = "<li>No expenses found.</li>";
      status.textContent = "";
      return;
    }
    list.innerHTML = data
      .map((e) => {
        const statusBadge = 
          e.status === "approved" ? '<span class="badge badge-success">Approved</span>' :
          e.status === "rejected" ? '<span class="badge badge-danger">Rejected</span>' :
          e.status === "reimbursed" ? '<span class="badge badge-info">Reimbursed</span>' :
          '<span class="badge badge-warning">Pending</span>';
        
        const actions = e.status === "pending" && currentUserRole !== "employee" 
          ? `<button class="button-small" onclick="approveExpense(${e.id})">Approve</button>
             <button class="button-small button-danger" onclick="rejectExpense(${e.id})">Reject</button>`
          : e.status === "approved" && currentUserRole === "admin"
          ? `<button class="button-small" onclick="reimburseExpense(${e.id})">Mark Reimbursed</button>`
          : "";
        
        return `
          <li>
            <strong>${e.category}</strong> - ${e.amount} ${e.currency} ${statusBadge}
            <br><small>${e.description || "No description"}</small>
            <br><small>Submitted: ${new Date(e.submitted_at).toLocaleDateString()}</small>
            ${actions}
          </li>`;
      })
      .join("");
    status.textContent = `Total: ${data.length} expenses`;
  } catch (err) {
    status.textContent = "Failed to load expenses.";
    console.error(err);
  }
}

async function approveExpense(id) {
  try {
    await fetch(`${API}/expenses/${id}/approve`, {
      method: "PATCH",
      headers: { Authorization: `Bearer ${getToken()}` },
    });
    alert("Expense approved!");
    loadExpenses();
  } catch (err) {
    alert("Failed to approve expense.");
    console.error(err);
  }
}

async function rejectExpense(id) {
  const notes = prompt("Rejection reason (optional):");
  try {
    await fetch(`${API}/expenses/${id}/reject?notes=${encodeURIComponent(notes || "")}`, {
      method: "PATCH",
      headers: { Authorization: `Bearer ${getToken()}` },
    });
    alert("Expense rejected!");
    loadExpenses();
  } catch (err) {
    alert("Failed to reject expense.");
    console.error(err);
  }
}

async function reimburseExpense(id) {
  try {
    await fetch(`${API}/expenses/${id}/reimburse`, {
      method: "PATCH",
      headers: { Authorization: `Bearer ${getToken()}` },
    });
    alert("Expense marked as reimbursed!");
    loadExpenses();
  } catch (err) {
    alert("Failed to reimburse expense.");
    console.error(err);
  }
}

async function loadPolicies() {
  const res = await fetch(`${API}/compliance/policies`);
  const data = await res.json();
  const list = document.getElementById("policyList");
  list.innerHTML = data.map(p => `<li>${p.title}</li>`).join("");
}

async function loadAcknowledgments() {
  const res = await fetch(`${API}/compliance/acknowledgments`);
  const data = await res.json();
  const list = document.getElementById("acknowledgmentList");
  list.innerHTML = data.map(a => `<li>Employee ${a.employee_id}: Policy ${a.policy_id}</li>`).join("");
}

async function loadAuditLogs() {
  const res = await fetch(`${API}/compliance/audit-logs`);
  const data = await res.json();
  const list = document.getElementById("auditLogList");
  list.innerHTML = data.map(l => `<li>${l.actor}: ${l.action} ${l.entity}</li>`).join("");
}

async function loadRoles() {
  const res = await fetch(`${API}/auth/roles`);
  const data = await res.json();
  const list = document.getElementById("roleList");
  list.innerHTML = data.map(r => `<li>${r.name}</li>`).join("");
}

async function loadPermissions() {
  const res = await fetch(`${API}/auth/permissions`);
  const data = await res.json();
  const list = document.getElementById("permissionList");
  list.innerHTML = data.map(p => `<li>${p.name}</li>`).join("");
  const checkboxContainer = document.getElementById("permissionCheckboxes");
  if (checkboxContainer) {
    checkboxContainer.innerHTML = data
      .map(
        (p) =>
          `<label class="checkbox-item"><input type="checkbox" value="${p.id}" />${p.name}</label>`
      )
      .join("");
  }
}

async function loadRolePermissions() {
  const res = await fetch(`${API}/auth/role-permissions`);
  const data = await res.json();
  const list = document.getElementById("rolePermissionList");
  list.innerHTML = data.map(rp => `<li>Role ${rp.role_id}: Permission ${rp.permission_id}</li>`).join("");
}

const fetchList = async (url) => {
  try {
    const res = await fetch(url);
    if (!res.ok) return [];
    return await res.json();
  } catch (err) {
    return [];
  }
};

const renderSimpleList = (listId, items, formatter) => {
  const list = document.getElementById(listId);
  if (!list) return;
  if (!items || !items.length) {
    list.innerHTML = "";
    return;
  }
  list.innerHTML = items.map(formatter).join("");
};

async function loadComplianceInfrastructure() {
  const [rules, updates, disclaimers] = await Promise.all([
    fetchList(`${API}/compliance-infrastructure/rules`),
    fetchList(`${API}/compliance-infrastructure/updates`),
    fetchList(`${API}/compliance-infrastructure/disclaimers`),
  ]);
  renderSimpleList("complianceRuleList", rules, (r) => `<li>${r.country}: ${r.rule_type} ${r.version}</li>`);
  renderSimpleList("complianceUpdateList", updates, (u) => `<li>${u.country}: ${u.title}</li>`);
  renderSimpleList("complianceDisclaimerList", disclaimers, (d) => `<li>${d.country}: ${d.version}</li>`);
}

async function loadLocalizationSettings() {
  const settings = await fetchList(`${API}/localization/settings`);
  renderSimpleList("localizationList", settings, (s) => `<li>${s.country}: ${s.language_code} (${s.timezone})</li>`);
}

async function loadDataGovernance() {
  const [policies, purgeRules, anonJobs, tags, accessLogs] = await Promise.all([
    fetchList(`${API}/data-governance/retention-policies`),
    fetchList(`${API}/data-governance/purge-rules`),
    fetchList(`${API}/data-governance/anonymization-jobs`),
    fetchList(`${API}/data-governance/classification-tags`),
    fetchList(`${API}/data-governance/access-logs`),
  ]);
  renderSimpleList("retentionPolicyList", policies, (p) => `<li>${p.country}: ${p.data_domain} (${p.retention_days} days)</li>`);
  renderSimpleList("purgeRuleList", purgeRules, (r) => `<li>Policy ${r.policy_id}: ${r.schedule}</li>`);
  renderSimpleList("anonymizationJobList", anonJobs, (j) => `<li>${j.target_type} ${j.target_id || ""}: ${j.status}</li>`);
  renderSimpleList("classificationTagList", tags, (t) => `<li>${t.entity_type} ${t.entity_id || ""}: ${t.classification}</li>`);
  renderSimpleList("accessLogList", accessLogs, (l) => `<li>${l.actor}: ${l.action} ${l.entity_type}</li>`);
}

async function loadScalabilityConfigs() {
  const [configs, ratePolicies] = await Promise.all([
    fetchList(`${API}/scalability/configs`),
    fetchList(`${API}/scalability/rate-limits`),
  ]);
  renderSimpleList("scalabilityConfigList", configs, (c) => `<li>${c.queue_backend || "queue"} / ${c.cache_backend || "cache"}</li>`);
  renderSimpleList("rateLimitPolicyList", ratePolicies, (r) => `<li>${r.name}: ${r.requests_per_minute}/min</li>`);
}

async function loadSecurityHardening() {
  const [sso, scim, mfa, ips, devices, keys] = await Promise.all([
    fetchList(`${API}/security-hardening/sso-providers`),
    fetchList(`${API}/security-hardening/scim`),
    fetchList(`${API}/security-hardening/mfa-policies`),
    fetchList(`${API}/security-hardening/ip-allowlist`),
    fetchList(`${API}/security-hardening/device-trust`),
    fetchList(`${API}/security-hardening/encryption-keys`),
  ]);
  renderSimpleList("ssoProviderList", sso, (p) => `<li>${p.name} (${p.provider_type})</li>`);
  renderSimpleList("scimList", scim, (c) => `<li>${c.provider_name}</li>`);
  renderSimpleList("mfaPolicyList", mfa, (m) => `<li>${m.mode}: ${m.allowed_methods || ""}</li>`);
  renderSimpleList("ipAllowlistList", ips, (i) => `<li>${i.name}: ${i.cidr}</li>`);
  renderSimpleList("deviceTrustList", devices, (d) => `<li>${d.name}</li>`);
  renderSimpleList("encryptionKeyList", keys, (k) => `<li>${k.key_alias} (${k.algorithm})</li>`);
}

async function loadOrgModeling() {
  const [costCenters, units, entities, links, services] = await Promise.all([
    fetchList(`${API}/org-modeling/cost-centers`),
    fetchList(`${API}/org-modeling/business-units`),
    fetchList(`${API}/org-modeling/legal-entities`),
    fetchList(`${API}/org-modeling/matrix-links`),
    fetchList(`${API}/org-modeling/shared-services`),
  ]);
  renderSimpleList("costCenterList", costCenters, (c) => `<li>${c.code}: ${c.name}</li>`);
  renderSimpleList("businessUnitList", units, (u) => `<li>${u.name}</li>`);
  renderSimpleList("legalEntityList", entities, (e) => `<li>${e.name} (${e.country})</li>`);
  renderSimpleList("orgMatrixList", links, (l) => `<li>Employee ${l.employee_id} -> ${l.manager_id}</li>`);
  renderSimpleList("sharedServiceList", services, (s) => `<li>${s.name}</li>`);
}

async function loadCompensation() {
  const [plans, schedules, grants, options, capTable, ltip] = await Promise.all([
    fetchList(`${API}/compensation/equity-plans`),
    fetchList(`${API}/compensation/vesting-schedules`),
    fetchList(`${API}/compensation/equity-grants`),
    fetchList(`${API}/compensation/stock-options`),
    fetchList(`${API}/compensation/cap-table`),
    fetchList(`${API}/compensation/ltip-plans`),
  ]);
  renderSimpleList("equityPlanList", plans, (p) => `<li>${p.name}: ${p.total_shares} ${p.currency}</li>`);
  renderSimpleList("vestingScheduleList", schedules, (s) => `<li>${s.name}: ${s.vest_months} months</li>`);
  renderSimpleList("equityGrantList", grants, (g) => `<li>Employee ${g.employee_id}: ${g.shares_granted}</li>`);
  renderSimpleList("stockOptionList", options, (o) => `<li>Employee ${o.employee_id}: ${o.shares}</li>`);
  renderSimpleList("capTableList", capTable, (c) => `<li>${c.entity_name}: ${c.ownership_percent}%</li>`);
  renderSimpleList("ltipPlanList", ltip, (l) => `<li>${l.name}</li>`);
}

async function loadWorkforcePlanning() {
  const [forecasts, scenarios, costs, budgets] = await Promise.all([
    fetchList(`${API}/workforce-planning/headcount-forecasts`),
    fetchList(`${API}/workforce-planning/scenarios`),
    fetchList(`${API}/workforce-planning/cost-simulations`),
    fetchList(`${API}/workforce-planning/department-budgets`),
  ]);
  renderSimpleList("headcountForecastList", forecasts, (f) => `<li>${f.department} ${f.period}: ${f.actual_headcount}/${f.budgeted_headcount}</li>`);
  renderSimpleList("workforceScenarioList", scenarios, (s) => `<li>${s.name}</li>`);
  renderSimpleList("workforceCostList", costs, (c) => `<li>Scenario ${c.scenario_id}: ${c.total_cost} ${c.currency}</li>`);
  renderSimpleList("departmentBudgetList", budgets, (b) => `<li>${b.department} ${b.period}: ${b.actual_amount}/${b.budget_amount}</li>`);
}

async function loadDocumentTemplates() {
  const [templates, variables, requests] = await Promise.all([
    fetchList(`${API}/document-templates/templates`),
    fetchList(`${API}/document-templates/variables`),
    fetchList(`${API}/document-templates/generation-requests`),
  ]);
  renderSimpleList("documentTemplateList", templates, (t) => `<li>${t.name} ${t.version}</li>`);
  renderSimpleList("templateVariableList", variables, (v) => `<li>${v.template_id}: ${v.name}</li>`);
  renderSimpleList("documentGenerationList", requests, (r) => `<li>Template ${r.template_id}: ${r.status}</li>`);
}

async function loadMarketplace() {
  const [plugins, apps, webhooks, ratePolicies] = await Promise.all([
    fetchList(`${API}/marketplace/plugins`),
    fetchList(`${API}/marketplace/developer-apps`),
    fetchList(`${API}/marketplace/webhooks`),
    fetchList(`${API}/marketplace/rate-policies`),
  ]);
  renderSimpleList("marketplacePluginList", plugins, (p) => `<li>${p.name} ${p.version || ""}</li>`);
  renderSimpleList("developerAppList", apps, (a) => `<li>${a.name} (${a.status})</li>`);
  renderSimpleList("webhookList", webhooks, (w) => `<li>${w.event_type} -> ${w.target_url}</li>`);
  renderSimpleList("apiRatePolicyList", ratePolicies, (r) => `<li>${r.name}: ${r.requests_per_minute}/min</li>`);
}

const handleSimpleForm = (formId, url, onDone) => {
  const form = document.getElementById(formId);
  if (!form) return;
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const payload = Object.fromEntries(new FormData(e.target).entries());
    await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    e.target.reset();
    if (onDone) onDone();
  });
};

document.getElementById("employeeForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  const payload = Object.fromEntries(form.entries());
  if (!payload.pay_type) {
    payload.pay_type = "monthly";
  }
  if (!payload.hourly_rate) {
    payload.hourly_rate = 0;
  }
  await fetch(`${API}/employees`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
  e.target.reset();
  loadEmployees();
  loadSummary();
});

document.getElementById("careerChangeForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  const payload = Object.fromEntries(form.entries());
  await fetch(`${API}/employees/career-changes`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  e.target.reset();
  loadCareerChanges();
});

const careerChangeList = document.getElementById("careerChangeList");
if (careerChangeList) {
  careerChangeList.addEventListener("click", async (e) => {
    const button = e.target.closest("button");
    if (!button) return;
    const action = button.dataset.action;
    const requestId = button.dataset.id;
    if (!action || !requestId) return;
    await fetch(`${API}/employees/career-changes/${requestId}/${action}`, { method: "POST" });
    loadCareerChanges();
  });
}

document.getElementById("leaveForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  const payload = Object.fromEntries(form.entries());
  await fetch(`${API}/leave/requests`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
  e.target.reset();
  loadLeaves();
  loadSummary();
});

document.getElementById("jobForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  const payload = Object.fromEntries(form.entries());
  await fetch(`${API}/recruitment/job-postings`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
  e.target.reset();
  loadJobs();
  loadSummary();
});

document.getElementById("candidateForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  const payload = Object.fromEntries(form.entries());
  await fetch(`${API}/recruitment/candidates`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
  e.target.reset();
  loadCandidates();
  loadSummary();
});

const resumeStatus = document.getElementById("resumeStatus");
const cvSkillCheckStatus = document.getElementById("cvSkillCheckStatus");
const cvSkillCheckList = document.getElementById("cvSkillCheckList");
const setStatus = (msg, type) => {
  if (!resumeStatus) return;
  resumeStatus.textContent = msg;
  resumeStatus.className = `status ${type || ""}`.trim();
};

const setCvSkillCheckStatus = (msg, type) => {
  if (!cvSkillCheckStatus) return;
  cvSkillCheckStatus.textContent = msg;
  cvSkillCheckStatus.className = `status ${type || ""}`.trim();
};

const candidateImportStatus = document.getElementById("candidateImportStatus");
const candidateImportErrors = document.getElementById("candidateImportErrors");
const setCandidateImportStatus = (msg, type) => {
  if (!candidateImportStatus) return;
  candidateImportStatus.textContent = msg;
  candidateImportStatus.className = `status ${type || ""}`.trim();
};
const renderCandidateImportErrors = (errors) => {
  if (!candidateImportErrors) return;
  if (!errors || !errors.length) {
    candidateImportErrors.innerHTML = "";
    return;
  }
  candidateImportErrors.innerHTML = errors.map(e => `<li>Row ${e.row}: ${e.message}</li>`).join("");
};

document.getElementById("resumeUploadForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  const candidateId = form.get("candidate_id");
  const file = form.get("resume");
  if (!file || !candidateId) {
    setStatus("Candidate ID and file are required.", "error");
    return;
  }
  const uploadForm = new FormData();
  uploadForm.append("file", file);
  setStatus("Uploading...", "");
  try {
    const res = await fetch(`${API}/recruitment/candidates/${candidateId}/resume`, { method: "POST", body: uploadForm });
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      setStatus(err.detail || "Upload failed.", "error");
      return;
    }
    setStatus("CV uploaded successfully.", "ok");
    e.target.reset();
  } catch (err) {
    setStatus("Upload failed. Check API connection or CORS.", "error");
  }
});

document.getElementById("candidateImportForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  const file = form.get("file");
  if (!file) {
    setCandidateImportStatus("Please select an .xlsx file.", "error");
    return;
  }
  const uploadForm = new FormData();
  uploadForm.append("file", file);
  setCandidateImportStatus("Importing candidates...", "");
  renderCandidateImportErrors([]);
  try {
    const res = await fetch(`${API}/recruitment/candidates/import`, { method: "POST", body: uploadForm });
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      setCandidateImportStatus(err.detail || "Import failed.", "error");
      return;
    }
    const result = await res.json();
    setCandidateImportStatus(`Imported ${result.created} candidate(s). ${result.failed} failed.`, result.failed ? "error" : "ok");
    renderCandidateImportErrors(result.errors || []);
    e.target.reset();
    loadCandidates();
    loadSummary();
  } catch (err) {
    setCandidateImportStatus("Import failed. Check API connection or CORS.", "error");
  }
});

document.getElementById("resumeParseForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  const candidateId = form.get("candidate_id");
  setStatus("Parsing...", "");
  try {
    const res = await fetch(`${API}/recruitment/candidates/${candidateId}/parse`, { method: "POST" });
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      setStatus(err.detail || "Parse failed.", "error");
      return;
    }
    setStatus("CV parsed.", "ok");
    e.target.reset();
    loadCandidates();
  } catch (err) {
    setStatus("Parse failed. Check API connection or CORS.", "error");
  }
});

document.getElementById("resumeExportForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  const candidateId = form.get("candidate_id");
  const format = form.get("format") || "pdf";
  setStatus("Exporting...", "");
  try {
    const res = await fetch(`${API}/recruitment/candidates/${candidateId}/export?format=${encodeURIComponent(format)}`, { method: "POST" });
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      setStatus(err.detail || "Export failed.", "error");
      return;
    }
    setStatus("CV exported.", "ok");
    e.target.reset();
    loadResumeExports();
  } catch (err) {
    setStatus("Export failed. Check API connection or CORS.", "error");
  }
});

document.getElementById("cvSkillCheckForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  const candidateId = form.get("candidate_id");
  if (!candidateId) return;
  setCvSkillCheckStatus("Checking CV skills...", "");
  if (cvSkillCheckList) {
    cvSkillCheckList.innerHTML = "";
  }
  try {
    const res = await fetch(`${API}/recruitment/candidates/${candidateId}/skill-check`);
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      setCvSkillCheckStatus(err.detail || "Skill check failed", "error");
      return;
    }
    const data = await res.json();
    const results = data.matched_skills || [];
      if (cvSkillCheckList) {
        cvSkillCheckList.innerHTML = results
          .map((item) => {
            const years = item.years_experience ? `${item.years_experience} yrs` : "";
            const score = item.weighted_score !== null && item.weighted_score !== undefined ? `Score ${item.weighted_score}` : "";
            const meta = [item.expertise, years, score, `Hits ${item.occurrences}`].filter(Boolean).join(" · ");
            return `<li>${item.skill}: ${meta}</li>`;
          })
          .join("");
      }
    setCvSkillCheckStatus(`Found ${results.length} skill(s).`, "ok");
  } catch (err) {
    setCvSkillCheckStatus("Skill check failed", "error");
  }
});

document.getElementById("recommendationForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  const payload = Object.fromEntries(form.entries());
  await fetch(`${API}/recruitment/recommendations`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
  e.target.reset();
  loadRecommendations();
});

const recommendationAutoStatus = document.getElementById("recommendationAutoStatus");
const setRecommendationAutoStatus = (msg, type) => {
  if (!recommendationAutoStatus) return;
  recommendationAutoStatus.textContent = msg;
  recommendationAutoStatus.className = `status ${type || ""}`.trim();
};

const recommendationAutoForm = document.getElementById("recommendationAutoForm");
if (recommendationAutoForm) {
  recommendationAutoForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const form = new FormData(e.target);
    const candidateId = form.get("candidate_id");
    if (!candidateId) return;
    setRecommendationAutoStatus("Generating recommendation...", "");
    try {
      const res = await fetch(`${API}/recruitment/candidates/${candidateId}/recommendation`, { method: "POST" });
      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        setRecommendationAutoStatus(err.detail || "Failed to generate recommendation.", "error");
        return;
      }
      await res.json();
      setRecommendationAutoStatus("Recommendation created.", "ok");
      e.target.reset();
      loadRecommendations();
    } catch (err) {
      setRecommendationAutoStatus("Failed to generate recommendation.", "error");
    }
  });
}

document.getElementById("payrollCalculatorForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  const grossSalary = form.get("gross_salary");
  const country = form.get("country");
  const resultDiv = document.getElementById("payrollCalculatorResult");
  
  if (!grossSalary || !country) {
    resultDiv.innerHTML = '<p class="error">Please enter gross salary and select a country.</p>';
    return;
  }
  
  resultDiv.innerHTML = '<p>Calculating...</p>';
  
  try {
    const res = await fetch(
      `${API}/payroll/calculate?gross_salary=${grossSalary}&country=${encodeURIComponent(country)}`,
      {
        method: "POST",
        headers: { Authorization: `Bearer ${getToken()}` },
      }
    );
    
    if (!res.ok) {
      throw new Error("Calculation failed");
    }
    
    const data = await res.json();
    const calc = data.calculation;
    
    // Format the result in a nice table
    let html = `
      <div class="calculation-results">
        <h4>Payroll Breakdown for ${country}</h4>
        <table class="payroll-table">
          <tr>
            <td><strong>Gross Salary:</strong></td>
            <td>${calc.gross_salary.toFixed(2)} ${calc.currency}</td>
          </tr>
    `;
    
    // Add country-specific details
    if (calc.employee_contributions) {
      html += `<tr><td>Employee Social Contributions:</td><td>${calc.employee_contributions.toFixed(2)} ${calc.currency}</td></tr>`;
    }
    if (calc.employee_pension) {
      html += `<tr><td>Employee Pension:</td><td>${calc.employee_pension.toFixed(2)} ${calc.currency}</td></tr>`;
    }
    if (calc.employee_healthcare) {
      html += `<tr><td>Employee Healthcare:</td><td>${calc.employee_healthcare.toFixed(2)} ${calc.currency}</td></tr>`;
    }
    if (calc.employee_ni) {
      html += `<tr><td>Employee National Insurance:</td><td>${calc.employee_ni.toFixed(2)} ${calc.currency}</td></tr>`;
    }
    if (calc.social_security) {
      html += `<tr><td>Social Security:</td><td>${calc.social_security.toFixed(2)} ${calc.currency}</td></tr>`;
    }
    if (calc.medicare) {
      html += `<tr><td>Medicare:</td><td>${calc.medicare.toFixed(2)} ${calc.currency}</td></tr>`;
    }
    if (calc.income_tax) {
      html += `<tr><td>Income Tax:</td><td>${calc.income_tax.toFixed(2)} ${calc.currency}</td></tr>`;
    }
    if (calc.federal_tax) {
      html += `<tr><td>Federal Tax:</td><td>${calc.federal_tax.toFixed(2)} ${calc.currency}</td></tr>`;
    }
    
    html += `
          <tr class="total-row">
            <td><strong>Net Salary:</strong></td>
            <td><strong>${calc.net_salary.toFixed(2)} ${calc.currency}</strong></td>
          </tr>
          <tr>
            <td>Employer Contributions:</td>
            <td>${calc.employer_contributions ? calc.employer_contributions.toFixed(2) : calc.employer_ni ? calc.employer_ni.toFixed(2) : '0.00'} ${calc.currency}</td>
          </tr>
          <tr class="total-row">
            <td><strong>Total Employer Cost:</strong></td>
            <td><strong>${calc.total_employer_cost.toFixed(2)} ${calc.currency}</strong></td>
          </tr>
        </table>
      </div>
    `;
    
    resultDiv.innerHTML = html;
  } catch (err) {
    console.error(err);
    resultDiv.innerHTML = '<p class="error">Failed to calculate payroll. Please try again.</p>';
  }
});

document.getElementById("payrollForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  const payload = Object.fromEntries(form.entries());
  await fetch(`${API}/payroll/runs`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
  e.target.reset();
  loadPayrolls();
  loadSummary();
});

document.getElementById("salaryStructureForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  const payload = Object.fromEntries(form.entries());
  await fetch(`${API}/payroll/salary-structures`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
  e.target.reset();
  loadSalaryStructures();
});

if (deductionForm) {
  deductionForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const form = new FormData(e.target);
    const payload = Object.fromEntries(form.entries());
    if (!payload.employee_id) {
      delete payload.employee_id;
    } else {
      payload.employee_id = Number(payload.employee_id);
    }
    const url = deductionEditingId
      ? `${API}/payroll/deductions/${deductionEditingId}`
      : `${API}/payroll/deductions`;
    const method = deductionEditingId ? "PUT" : "POST";
    setDeductionStatus("Saving deduction...", "");
    const res = await fetch(url, { method, headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      setDeductionStatus(err.detail || "Unable to save deduction.", "error");
      return;
    }
    deductionEditingId = null;
    setDeductionStatus("Deduction saved.", "ok");
    e.target.reset();
    loadPayrollDeductions();
  });
}

if (deductionList) {
  deductionList.addEventListener("click", async (e) => {
    const button = e.target.closest("button");
    if (!button) return;
    const action = button.dataset.action;
    const id = button.dataset.id;
    if (!action || !id) return;
    if (action === "delete") {
      setDeductionStatus("Deleting deduction...", "");
      await fetch(`${API}/payroll/deductions/${id}`, { method: "DELETE" });
      setDeductionStatus("Deduction deleted.", "ok");
      loadPayrollDeductions();
      return;
    }
    if (action === "edit") {
      const res = await fetch(`${API}/payroll/deductions`);
      const data = await res.json();
      const match = data.find((item) => String(item.id) === String(id));
      if (!match || !deductionForm) return;
      deductionEditingId = match.id;
      deductionForm.querySelector("[name='employee_id']").value = match.employee_id || "";
      deductionForm.querySelector("[name='name']").value = match.name || "";
      deductionForm.querySelector("[name='formula']").value = match.formula || "";
      deductionForm.querySelector("[name='notes']").value = match.notes || "";
      setDeductionStatus("Editing deduction. Save to update.", "");
    }
  });
}

document.getElementById("payslipForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  const payload = Object.fromEntries(form.entries());
  await fetch(`${API}/payroll/payslips`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
  e.target.reset();
  loadPayslips();
});

document.getElementById("attendanceForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  const payload = Object.fromEntries(form.entries());
  await fetch(`${API}/attendance/records`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
  e.target.reset();
  loadAttendance();
});

document.getElementById("shiftForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  const payload = Object.fromEntries(form.entries());
  await fetch(`${API}/attendance/shifts`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
  e.target.reset();
  loadShifts();
});

document.getElementById("attendanceRuleForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  const payload = Object.fromEntries(form.entries());
  await fetch(`${API}/attendance/rules`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
  e.target.reset();
  loadAttendanceRules();
});

document.getElementById("holidayForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  const payload = Object.fromEntries(form.entries());
  await fetch(`${API}/attendance/holidays`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
  e.target.reset();
  loadHolidays();
});

document.getElementById("onboardingForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  const payload = Object.fromEntries(form.entries());
  await fetch(`${API}/onboarding/tasks`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
  e.target.reset();
  loadOnboarding();
});

document.getElementById("offboardingForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  const payload = Object.fromEntries(form.entries());
  await fetch(`${API}/offboarding/tasks`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
  e.target.reset();
  loadOffboarding();
});

document.getElementById("assetForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  const payload = Object.fromEntries(form.entries());
  await fetch(`${API}/offboarding/assets`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
  e.target.reset();
  loadAssets();
});

document.getElementById("exitInterviewForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  const payload = Object.fromEntries(form.entries());
  await fetch(`${API}/offboarding/exit-interviews`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
  e.target.reset();
  loadExitInterviews();
});

document.getElementById("finalSettlementForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  const payload = Object.fromEntries(form.entries());
  await fetch(`${API}/offboarding/final-settlements`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
  e.target.reset();
  loadFinalSettlements();
});

document.getElementById("reviewForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  const payload = Object.fromEntries(form.entries());
  await fetch(`${API}/performance/reviews`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
  e.target.reset();
  loadReviews();
});

document.getElementById("goalForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  const payload = Object.fromEntries(form.entries());
  await fetch(`${API}/performance/goals`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
  e.target.reset();
  loadGoals();
});

document.getElementById("promotionForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  const payload = Object.fromEntries(form.entries());
  await fetch(`${API}/performance/promotions`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
  e.target.reset();
  loadPromotions();
});

document.getElementById("trainingProgramForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  const payload = Object.fromEntries(form.entries());
  await fetch(`${API}/training/programs`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
  e.target.reset();
  loadTrainingPrograms();
});

document.getElementById("trainingEnrollmentForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  const payload = Object.fromEntries(form.entries());
  await fetch(`${API}/training/enrollments`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
  e.target.reset();
  loadTrainingEnrollments();
});

document.getElementById("trainingFeedbackForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  const payload = Object.fromEntries(form.entries());
  await fetch(`${API}/training/feedback`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
  e.target.reset();
  loadTrainingFeedback();
});

document.getElementById("learningHistoryForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  const payload = Object.fromEntries(form.entries());
  await fetch(`${API}/training/learning-history`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
  e.target.reset();
  loadLearningHistory();
});

document.getElementById("skillForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  const payload = Object.fromEntries(form.entries());
  await fetch(`${API}/training/skills`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
  e.target.reset();
  loadSkills();
});

document.getElementById("employeeSkillForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  const payload = Object.fromEntries(form.entries());
  await fetch(`${API}/training/employee-skills`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
  e.target.reset();
  loadEmployeeSkills();
});

document.getElementById("certificationForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  const payload = Object.fromEntries(form.entries());
  await fetch(`${API}/training/certifications`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
  e.target.reset();
  loadCertifications();
});

document.getElementById("benefitForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  const payload = Object.fromEntries(form.entries());
  await fetch(`${API}/benefits`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
  e.target.reset();
  loadBenefits();
});

document.getElementById("bonusApprovalForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  const payload = Object.fromEntries(form.entries());
  await fetch(`${API}/benefits/bonus-approvals`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
  e.target.reset();
  loadBonusApprovals();
});

document.getElementById("salaryRevisionForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  const payload = Object.fromEntries(form.entries());
  await fetch(`${API}/benefits/salary-revisions`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
  e.target.reset();
  loadSalaryRevisions();
});

document.getElementById("expenseForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  const payload = Object.fromEntries(form.entries());
  try {
    const res = await fetch(`${API}/expenses`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${getToken()}`,
      },
      body: JSON.stringify(payload),
    });
    if (res.ok) {
      alert("Expense submitted successfully!");
      e.target.reset();
      loadExpenses();
    } else {
      alert("Failed to submit expense.");
    }
  } catch (err) {
    alert("Error submitting expense.");
    console.error(err);
  }
});

document.getElementById("policyForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  const payload = Object.fromEntries(form.entries());
  await fetch(`${API}/compliance/policies`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
  e.target.reset();
  loadPolicies();
});

document.getElementById("acknowledgmentForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  const payload = Object.fromEntries(form.entries());
  await fetch(`${API}/compliance/acknowledgments`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
  e.target.reset();
  loadAcknowledgments();
});

document.getElementById("auditLogForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  const payload = Object.fromEntries(form.entries());
  await fetch(`${API}/compliance/audit-logs`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
  e.target.reset();
  loadAuditLogs();
});

document.getElementById("roleForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  const payload = Object.fromEntries(form.entries());
  await fetch(`${API}/auth/roles`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
  e.target.reset();
  loadRoles();
});

document.getElementById("permissionForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  const payload = Object.fromEntries(form.entries());
  await fetch(`${API}/auth/permissions`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
  e.target.reset();
  loadPermissions();
});

document.getElementById("rolePermissionForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  const roleId = form.get("role_id");
  if (!roleId) return;
  const checkboxContainer = document.getElementById("permissionCheckboxes");
  const selected = checkboxContainer
    ? Array.from(checkboxContainer.querySelectorAll("input[type=checkbox]:checked")).map((cb) => cb.value)
    : [];
  if (!selected.length) return;
  for (const permissionId of selected) {
    const payload = { role_id: Number(roleId), permission_id: Number(permissionId) };
    await fetch(`${API}/auth/role-permissions`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
  }
  e.target.reset();
  loadRolePermissions();
});

handleSimpleForm("complianceRuleForm", `${API}/compliance-infrastructure/rules`, loadComplianceInfrastructure);
handleSimpleForm("complianceUpdateForm", `${API}/compliance-infrastructure/updates`, loadComplianceInfrastructure);
handleSimpleForm("complianceDisclaimerForm", `${API}/compliance-infrastructure/disclaimers`, loadComplianceInfrastructure);
handleSimpleForm("localizationForm", `${API}/localization/settings`, loadLocalizationSettings);
handleSimpleForm("retentionPolicyForm", `${API}/data-governance/retention-policies`, loadDataGovernance);
handleSimpleForm("purgeRuleForm", `${API}/data-governance/purge-rules`, loadDataGovernance);
handleSimpleForm("anonymizationJobForm", `${API}/data-governance/anonymization-jobs`, loadDataGovernance);
handleSimpleForm("classificationTagForm", `${API}/data-governance/classification-tags`, loadDataGovernance);
handleSimpleForm("accessLogForm", `${API}/data-governance/access-logs`, loadDataGovernance);
handleSimpleForm("scalabilityConfigForm", `${API}/scalability/configs`, loadScalabilityConfigs);
handleSimpleForm("rateLimitPolicyForm", `${API}/scalability/rate-limits`, loadScalabilityConfigs);
handleSimpleForm("ssoProviderForm", `${API}/security-hardening/sso-providers`, loadSecurityHardening);
handleSimpleForm("scimForm", `${API}/security-hardening/scim`, loadSecurityHardening);
handleSimpleForm("mfaPolicyForm", `${API}/security-hardening/mfa-policies`, loadSecurityHardening);
handleSimpleForm("ipAllowlistForm", `${API}/security-hardening/ip-allowlist`, loadSecurityHardening);
handleSimpleForm("deviceTrustForm", `${API}/security-hardening/device-trust`, loadSecurityHardening);
handleSimpleForm("encryptionKeyForm", `${API}/security-hardening/encryption-keys`, loadSecurityHardening);
handleSimpleForm("costCenterForm", `${API}/org-modeling/cost-centers`, loadOrgModeling);
handleSimpleForm("businessUnitForm", `${API}/org-modeling/business-units`, loadOrgModeling);
handleSimpleForm("legalEntityForm", `${API}/org-modeling/legal-entities`, loadOrgModeling);
handleSimpleForm("orgMatrixForm", `${API}/org-modeling/matrix-links`, loadOrgModeling);
handleSimpleForm("sharedServiceForm", `${API}/org-modeling/shared-services`, loadOrgModeling);
handleSimpleForm("equityPlanForm", `${API}/compensation/equity-plans`, loadCompensation);
handleSimpleForm("vestingScheduleForm", `${API}/compensation/vesting-schedules`, loadCompensation);
handleSimpleForm("equityGrantForm", `${API}/compensation/equity-grants`, loadCompensation);
handleSimpleForm("stockOptionForm", `${API}/compensation/stock-options`, loadCompensation);
handleSimpleForm("capTableForm", `${API}/compensation/cap-table`, loadCompensation);
handleSimpleForm("ltipPlanForm", `${API}/compensation/ltip-plans`, loadCompensation);
handleSimpleForm("headcountForecastForm", `${API}/workforce-planning/headcount-forecasts`, loadWorkforcePlanning);
handleSimpleForm("workforceScenarioForm", `${API}/workforce-planning/scenarios`, loadWorkforcePlanning);
handleSimpleForm("workforceCostForm", `${API}/workforce-planning/cost-simulations`, loadWorkforcePlanning);
handleSimpleForm("departmentBudgetForm", `${API}/workforce-planning/department-budgets`, loadWorkforcePlanning);
handleSimpleForm("documentTemplateForm", `${API}/document-templates/templates`, loadDocumentTemplates);
handleSimpleForm("templateVariableForm", `${API}/document-templates/variables`, loadDocumentTemplates);
handleSimpleForm("documentGenerationForm", `${API}/document-templates/generation-requests`, loadDocumentTemplates);
handleSimpleForm("marketplacePluginForm", `${API}/marketplace/plugins`, loadMarketplace);
handleSimpleForm("developerAppForm", `${API}/marketplace/developer-apps`, loadMarketplace);
handleSimpleForm("webhookForm", `${API}/marketplace/webhooks`, loadMarketplace);
handleSimpleForm("apiRatePolicyForm", `${API}/marketplace/rate-policies`, loadMarketplace);

refreshSession();
window.addEventListener("hashchange", handleRoute);
handleRoute();
