const API_BASE = window.location.protocol === "file:" ? "http://127.0.0.1:8000" : "";

const state = {
  userId: localStorage.getItem("investmentTracker.userId") || null,
  profiles: [],
  profile: null,
  portfolio: null,
  transactions: [],
  schedules: [],
};

const titles = {
  profiles: "Profiles",
  investments: "Investments",
  profile: "Profile",
  transactions: "Transactions",
  schedules: "Schedules",
  research: "Research",
};

function $(selector, root = document) {
  return root.querySelector(selector);
}

function $all(selector, root = document) {
  return [...root.querySelectorAll(selector)];
}

function setMessage(text, isError = false) {
  const message = $("#message");
  if (!text) {
    message.className = "message hidden";
    message.textContent = "";
    return;
  }
  message.className = `message${isError ? " error" : ""}`;
  message.textContent = text;
}

function apiErrorMessage(errorPayload) {
  return errorPayload?.error?.message || "Request failed";
}

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    },
  });
  if (!response.ok) {
    let payload = {};
    try {
      payload = await response.json();
    } catch {
      payload = {};
    }
    throw new Error(apiErrorMessage(payload));
  }
  if (response.status === 204) return null;
  return response.json();
}

function panValue(value) {
  return (value || "").toUpperCase().replace(/\s+/g, "");
}

function cleanPayload(payload) {
  return Object.fromEntries(
    Object.entries(payload).filter(([, value]) => value !== "" && value !== null && value !== undefined),
  );
}

function formPayload(form) {
  return cleanPayload(Object.fromEntries(new FormData(form).entries()));
}

function money(value) {
  const amount = Number(value || 0);
  return amount.toLocaleString("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 0,
  });
}

function setView(viewName) {
  if (!state.userId && viewName !== "profiles") viewName = "profiles";
  $all(".nav-item").forEach((item) => item.classList.toggle("active", item.dataset.view === viewName));
  $all(".view").forEach((view) => view.classList.toggle("active", view.id === `view-${viewName}`));
  $("#viewTitle").textContent = titles[viewName] || "Investment Tracker";
  $("#showProfileForm").classList.toggle("hidden", viewName !== "profiles");
  $("#showInvestmentForm").classList.toggle("hidden", viewName !== "investments" || !state.userId);
  renderHeader();
}

function openProfileForm() {
  const panel = $("#profileFormPanel");
  panel.classList.remove("hidden");
  panel.querySelector("input[name='profileName']").focus();
}

function closeProfileForm() {
  $("#profileFormPanel").classList.add("hidden");
}

function renderHeader() {
  if (!state.profile) {
    $("#viewMeta").textContent = "Select or create a profile to begin";
    $("#connectionState").textContent = "No profile";
    return;
  }
  $("#viewMeta").textContent = `${state.profile.profile_name} | ${state.profile.investors.length} investor${state.profile.investors.length === 1 ? "" : "s"}`;
  $("#connectionState").textContent = state.profile.profile_name;
}

function enableWorkspace(enabled) {
  $all(".nav-item").forEach((button) => {
    if (button.dataset.view !== "profiles") button.disabled = !enabled;
  });
}

function renderProfileOptions() {
  const select = $("#profileSelect");
  if (!state.profiles.length) {
    select.innerHTML = '<option value="">No profiles available</option>';
    $("#loadProfile").disabled = true;
    $("#noProfileHint").classList.remove("hidden");
    return;
  }
  $("#loadProfile").disabled = false;
  $("#noProfileHint").classList.add("hidden");
  select.innerHTML = [
    '<option value="">Select profile</option>',
    ...state.profiles.map((profile) => `<option value="${profile.id}">${profile.profile_name} (${profile.investor_count})</option>`),
  ].join("");
  if (state.userId) select.value = state.userId;
}

function renderProfile() {
  const summary = $("#profileSummary");
  if (!state.profile) {
    summary.className = "summary empty";
    summary.textContent = "No profile loaded";
    $("#familyList").innerHTML = '<div class="summary empty">No family details</div>';
    return;
  }
  summary.classList.remove("empty");
  summary.innerHTML = `
    <strong>${state.profile.profile_name}</strong>
    <span>${state.profile.base_currency} | ${state.profile.timezone}</span>
    <span>${state.profile.status}</span>
  `;
  $("#familyList").innerHTML = state.profile.investors
    .map(
      (investor) => `
      <article class="investor-card">
        <header>
          <strong>${investor.legal_name}</strong>
          <span class="badge">${investor.relationship}</span>
        </header>
        <span class="meta">PAN ending ${investor.pan_last4 || "----"}</span>
        <span class="meta">${investor.tax_profile} | ${investor.residency}</span>
      </article>
    `,
    )
    .join("");
}

function populateInvestorSelects() {
  const options = state.profile
    ? ['<option value="">Select investor</option>', ...state.profile.investors.map((investor) => `<option value="${investor.id}">${investor.legal_name}</option>`)]
    : ['<option value="">Select investor</option>'];
  $all("[data-select='investors']").forEach((select) => {
    const current = select.value;
    select.innerHTML = options.join("");
    select.value = current;
  });
}

function renderPortfolio() {
  const portfolio = state.portfolio;
  if (!portfolio) return;
  $("#totalInvested").textContent = money(portfolio.total_invested);
  $("#totalCurrent").textContent = money(portfolio.total_current_value);
  $("#totalPnl").textContent = money(portfolio.total_unrealized_pnl);
  $("#holdingCount").textContent = portfolio.investments.length;
  if (!portfolio.investments.length) {
    $("#portfolioList").innerHTML = '<div class="summary empty">No investments yet</div>';
    return;
  }
  $("#portfolioList").innerHTML = `
    <table>
      <thead>
        <tr>
          <th>Investment</th>
          <th>Type</th>
          <th>Investor</th>
          <th>Account</th>
          <th>Invested</th>
          <th>Current</th>
          <th>PnL</th>
        </tr>
      </thead>
      <tbody>
        ${portfolio.investments
          .map(
            (item) => `
            <tr>
              <td>${item.instrument_name}</td>
              <td>${item.asset_class}</td>
              <td>${item.investor_name}</td>
              <td>${item.account_label || "-"}</td>
              <td>${money(item.invested_amount)}</td>
              <td>${money(item.current_value)}</td>
              <td>${money(item.unrealized_pnl)}</td>
            </tr>
          `,
          )
          .join("")}
      </tbody>
    </table>
  `;
}

function renderTransactions() {
  if (!state.transactions.length) {
    $("#transactionList").innerHTML = '<div class="summary empty">No transactions found</div>';
    return;
  }
  $("#transactionList").innerHTML = `
    <table>
      <thead><tr><th>Date</th><th>Investment</th><th>Investor</th><th>Type</th><th>Quantity</th><th>Net</th><th>Status</th></tr></thead>
      <tbody>
        ${state.transactions
          .map(
            (item) => `
            <tr>
              <td>${item.trade_date}</td>
              <td>${item.instrument_name}</td>
              <td>${item.investor_name}</td>
              <td>${item.transaction_type}</td>
              <td>${item.quantity}</td>
              <td>${money(item.net_amount)}</td>
              <td>${item.status}</td>
            </tr>
          `,
          )
          .join("")}
      </tbody>
    </table>
  `;
}

function renderSchedules() {
  if (!state.schedules.length) {
    $("#scheduleList").innerHTML = '<div class="summary empty">No upcoming schedules</div>';
    return;
  }
  $("#scheduleList").innerHTML = `
    <table>
      <thead><tr><th>Due date</th><th>Type</th><th>Investment</th><th>Investor</th><th>Frequency</th><th>Amount</th><th>Status</th></tr></thead>
      <tbody>
        ${state.schedules
          .map(
            (item) => `
            <tr>
              <td>${item.next_due_date || "-"}</td>
              <td>${item.schedule_type}</td>
              <td>${item.instrument_name || "-"}</td>
              <td>${item.investor_name}</td>
              <td>${item.frequency}</td>
              <td>${money(item.amount)}</td>
              <td>${item.status}</td>
            </tr>
          `,
          )
          .join("")}
      </tbody>
    </table>
  `;
}

async function loadProfiles() {
  state.profiles = await request("/api/v1/profile");
  renderProfileOptions();
}

async function loadSelectedProfile(userId) {
  state.userId = userId;
  localStorage.setItem("investmentTracker.userId", userId);
  state.profile = await request(`/api/v1/profile/${userId}`);
  enableWorkspace(true);
  renderProfile();
  populateInvestorSelects();
  await loadPortfolio();
  await loadTransactions();
  await loadSchedules();
  setView("investments");
}

async function loadPortfolio() {
  if (!state.userId) return;
  state.portfolio = await request(`/api/v1/profile/${state.userId}/portfolio`);
  renderPortfolio();
}

async function loadTransactions(startDate = "", endDate = "") {
  if (!state.userId) return;
  const params = new URLSearchParams();
  if (startDate) params.set("start_date", startDate);
  if (endDate) params.set("end_date", endDate);
  const suffix = params.toString() ? `?${params}` : "";
  state.transactions = await request(`/api/v1/profile/${state.userId}/transactions${suffix}`);
  renderTransactions();
}

async function loadSchedules() {
  if (!state.userId) return;
  state.schedules = await request(`/api/v1/profile/${state.userId}/schedules`);
  renderSchedules();
}

async function refreshAll() {
  setMessage("");
  try {
    await loadProfiles();
    if (state.userId) {
      await loadSelectedProfile(state.userId);
    } else {
      enableWorkspace(false);
      renderProfile();
      renderPortfolio();
      renderTransactions();
      renderSchedules();
      setView("profiles");
    }
  } catch (error) {
    setMessage(error.message, true);
  }
}

function registerEvents() {
  $all(".nav-item").forEach((item) => item.addEventListener("click", () => setView(item.dataset.view)));
  $("#refreshAll").addEventListener("click", refreshAll);
  $("#showProfileForm").addEventListener("click", openProfileForm);
  $("#hideProfileForm").addEventListener("click", closeProfileForm);
  // Close the modal from common non-submit paths while keeping clicks inside the form intact.
  $("#profileFormPanel").addEventListener("click", (event) => {
    if (event.target === event.currentTarget) closeProfileForm();
  });
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && !$("#profileFormPanel").classList.contains("hidden")) closeProfileForm();
  });
  $("#loadProfile").addEventListener("click", async () => {
    const selected = $("#profileSelect").value;
    if (!selected) {
      setMessage("Select a profile first", true);
      return;
    }
    try {
      await loadSelectedProfile(selected);
    } catch (error) {
      setMessage(error.message, true);
    }
  });
  $("#showInvestmentForm").addEventListener("click", () => $("#investmentFormPanel").classList.remove("hidden"));
  $("#hideInvestmentForm").addEventListener("click", () => $("#investmentFormPanel").classList.add("hidden"));

  $("#registrationForm").addEventListener("submit", async (event) => {
    event.preventDefault();
    const data = new FormData(event.currentTarget);
    const payload = {
      profile_name: data.get("profileName").trim(),
      primary_investor: {
        legal_name: data.get("primaryName").trim(),
        pan: panValue(data.get("primaryPan")),
        relationship: "self",
        date_of_birth: data.get("primaryDob") || null,
        tax_profile: data.get("primaryTaxProfile"),
      },
      family_members: [],
    };
    try {
      const profile = await request("/api/v1/profile/register", { method: "POST", body: JSON.stringify(payload) });
      event.currentTarget.reset();
      closeProfileForm();
      await loadProfiles();
      await loadSelectedProfile(profile.id);
      setMessage("Profile created");
    } catch (error) {
      setMessage(error.message, true);
    }
  });

  $("#investmentForm").addEventListener("submit", async (event) => {
    event.preventDefault();
    const payload = cleanPayload(formPayload(event.currentTarget));
    try {
      state.portfolio = await request(`/api/v1/profile/${state.userId}/investments`, {
        method: "POST",
        body: JSON.stringify(payload),
      });
      event.currentTarget.reset();
      $("#investmentFormPanel").classList.add("hidden");
      renderPortfolio();
      await loadTransactions();
      setMessage("Investment added");
    } catch (error) {
      setMessage(error.message, true);
    }
  });

  $("#transactionFilter").addEventListener("submit", async (event) => {
    event.preventDefault();
    const data = new FormData(event.currentTarget);
    try {
      await loadTransactions(data.get("startDate"), data.get("endDate"));
    } catch (error) {
      setMessage(error.message, true);
    }
  });
}

registerEvents();
refreshAll();
