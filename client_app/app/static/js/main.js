/* =========================================================
   CLV CHETAN LEAVE MANAGEMENT - FRONTEND JAVASCRIPT
   Employee Leave Management System
   ========================================================= */

(function () {
    "use strict";

    const page = document.body.dataset.page || "";
    const role = document.body.dataset.role || "";

    const get = (id) => document.getElementById(id);

    const csrfElement = document.querySelector(
        'meta[name="csrf-token"]'
    );

    const csrf = csrfElement ? csrfElement.content : "";

    let toastTimer = null;

    /* =====================================================
       SECURITY: ESCAPE HTML
       ===================================================== */

    function escapeHtml(value) {
        return String(value == null ? "" : value)
            .replace(/[&<>"']/g, function (character) {
                const replacements = {
                    "&": "&amp;",
                    "<": "&lt;",
                    ">": "&gt;",
                    '"': "&quot;",
                    "'": "&#39;"
                };

                return replacements[character];
            });
    }

    /* =====================================================
       NOTIFICATIONS
       ===================================================== */

    function showToast(message) {
        const element = get("toast");

        if (!element) {
            console.log(message);
            return;
        }

        element.textContent = message;
        element.classList.add("show");

        clearTimeout(toastTimer);

        toastTimer = setTimeout(function () {
            element.classList.remove("show");
        }, 3800);
    }

    function showError(id, message) {
        const element = get(id);

        if (element) {
            element.textContent = message;
        } else {
            showToast(message);
        }
    }

    function setBusy(form, busy) {
        if (!form) {
            return;
        }

        const button = form.querySelector(
            '[type="submit"]'
        );

        if (button) {
            button.disabled = busy;
        }
    }

    /* =====================================================
       API COMMUNICATION
       ===================================================== */

    async function api(method, url, data) {
        try {
            return await $.ajax({
                url: url,
                method: method,
                contentType: "application/json",

                data: data === undefined
                    ? undefined
                    : JSON.stringify(data),

                headers: {
                    "X-CSRFToken": csrf
                },

                timeout: 15000
            });

        } catch (xhr) {
            const message =
                xhr.responseJSON?.message ||
                "Something went wrong. Please try again.";

            if (
                xhr.status === 401 &&
                page !== "login"
            ) {
                showToast(message);

                setTimeout(function () {
                    window.location.href = "/login";
                }, 1000);
            }

            throw new Error(message);
        }
    }

    /* =====================================================
       DATE FORMATTING
       ===================================================== */

    function formatDate(value) {
        if (!value) {
            return "";
        }

        const parts = value.split("-");

        if (parts.length !== 3) {
            return escapeHtml(value);
        }

        const year = Number(parts[0]);
        const month = Number(parts[1]);
        const day = Number(parts[2]);

        const date = new Date(
            Date.UTC(year, month - 1, day)
        );

        if (Number.isNaN(date.getTime())) {
            return "Invalid date";
        }

        const monthName = date.toLocaleString(
            "en",
            {
                month: "short",
                timeZone: "UTC"
            }
        );

        return `${day} ${monthName} ${year}`;
    }

    /* =====================================================
       STATUS BADGES
       ===================================================== */

    function statusBadge(status) {
        const safeStatus = escapeHtml(status);

        return `
            <span class="badge ${safeStatus}">
                ${safeStatus}
            </span>
        `;
    }

    /* =====================================================
       DASHBOARD STATISTICS
       ===================================================== */

    function updateStatistics(items) {
        const statistics = {
            Total: items.length,

            Pending: items.filter(function (item) {
                return item.status === "Pending";
            }).length,

            Approved: items.filter(function (item) {
                return item.status === "Approved";
            }).length,

            Rejected: items.filter(function (item) {
                return item.status === "Rejected";
            }).length
        };

        Object.keys(statistics).forEach(function (key) {
            const element = get("stat" + key);

            if (element) {
                element.textContent = statistics[key];
            }
        });
    }

    /* =====================================================
       EMPTY STATES
       ===================================================== */

    function emptyState(message) {
        return `
            <div class="empty">
                <strong>Nothing here yet</strong>
                <p>${escapeHtml(message)}</p>
            </div>
        `;
    }

    /* =====================================================
       LEAVE REQUEST TABLE
       ===================================================== */

    function createTableRow(item, showActions = false) {
        let actions = "";

        if (
            showActions &&
            role === "Employee" &&
            item.status === "Pending"
        ) {
            actions = `
                <div class="row-actions">

                    <button
                        type="button"
                        data-edit="${item.id}"
                    >
                        Edit
                    </button>

                    <button
                        type="button"
                        data-delete="${item.id}"
                    >
                        Cancel
                    </button>

                </div>
            `;
        }

        return `
            <tr>

                <td>
                    <strong>#${item.id}</strong>
                </td>

                <td>
                    ${escapeHtml(item.employee_name)}
                </td>

                <td>
                    <strong>
                        ${escapeHtml(item.leave_type)}
                    </strong>
                </td>

                <td>
                    ${formatDate(item.start_date)}
                    
                    ${formatDate(item.end_date)}
                </td>

                <td>
                    ${statusBadge(item.status)}
                </td>

                <td>
                    ${escapeHtml(item.admin_comment || "")}
                </td>

                ${
                    showActions
                        ? `<td>${actions}</td>`
                        : ""
                }

            </tr>
        `;
    }

    function createTable(items, showActions = false) {
        return `
            <div class="table-wrap">

                <table>

                    <thead>
                        <tr>
                            <th>ID</th>
                            <th>Employee</th>
                            <th>Leave Type</th>
                            <th>Dates</th>
                            <th>Status</th>
                            <th>Admin Comment</th>

                            ${
                                showActions
                                    ? "<th>Actions</th>"
                                    : ""
                            }
                        </tr>
                    </thead>

                    <tbody>
                        ${items.map(function (item) {
                            return createTableRow(
                                item,
                                showActions
                            );
                        }).join("")}
                    </tbody>

                </table>

            </div>
        `;
    }

    /* =====================================================
       DIALOG CONTROLS
       ===================================================== */

    function closeDialogs() {
        document.querySelectorAll(
            "dialog[open]"
        ).forEach(function (dialog) {
            dialog.close();
        });
    }

    document.querySelectorAll(
        "[data-close-dialog]"
    ).forEach(function (button) {
        button.addEventListener(
            "click",
            closeDialogs
        );
    });

    /* =====================================================
       MOBILE SIDEBAR
       ===================================================== */

    const menuButton = get("menuToggle");
    const sidebar = get("sidebar");

    if (menuButton && sidebar) {
        menuButton.addEventListener(
            "click",
            function () {
                sidebar.classList.toggle("open");
            }
        );
    }

    /* =====================================================
       LOGIN PAGE
       ===================================================== */

    if (page === "login") {
        const loginPanel = get("loginPanel");
        const signupPanel = get("signupPanel");
        const loginTab = get("loginTab");
        const signupTab = get("signupTab");

        function setAuthMode(mode) {
            const showSignup = mode === "signup";

            if (loginPanel && signupPanel) {
                loginPanel.hidden = showSignup;
                signupPanel.hidden = !showSignup;
            }

            if (loginTab && signupTab) {
                loginTab.classList.toggle("active", !showSignup);
                signupTab.classList.toggle("active", showSignup);
                loginTab.setAttribute(
                    "aria-selected",
                    String(!showSignup)
                );
                signupTab.setAttribute(
                    "aria-selected",
                    String(showSignup)
                );
            }
        }

        if (loginTab) {
            loginTab.addEventListener("click", function () {
                setAuthMode("login");
                window.history.replaceState(null, "", "/login");
            });
        }

        if (signupTab) {
            signupTab.addEventListener("click", function () {
                setAuthMode("signup");
                window.history.replaceState(null, "", "/signup");
            });
        }

        document.querySelectorAll("[data-auth-mode]").forEach(
            function (button) {
                button.addEventListener("click", function () {
                    const mode = button.dataset.authMode;
                    setAuthMode(mode);
                    window.history.replaceState(
                        null,
                        "",
                        mode === "signup" ? "/signup" : "/login"
                    );
                });
            }
        );

        document.querySelectorAll("[data-toggle-password]").forEach(
            function (button) {
                button.addEventListener("click", function () {
                    const input = get(button.dataset.togglePassword);

                    if (!input) {
                        return;
                    }

                    const showPassword = input.type === "password";
                    input.type = showPassword ? "text" : "password";
                    button.textContent = showPassword ? "Hide" : "Show";
                    button.setAttribute(
                        "aria-label",
                        showPassword ? "Hide password" : "Show password"
                    );
                });
            }
        );

        const loginForm = get("loginForm");

        if (loginForm) {
            loginForm.addEventListener(
                "submit",
                async function (event) {
                    event.preventDefault();

                    const form = event.currentTarget;

                    setBusy(form, true);
                    showError("formError", "");

                    const credentials = {
                        email: get("email").value.trim(),
                        password: get("password").value
                    };

                    try {
                        const response = await api(
                            "POST",
                            "/auth/login",
                            credentials
                        );

                        window.location.href =
                            response.redirect || "/dashboard";

                    } catch (error) {
                        showError(
                            "formError",
                            error.message
                        );

                    } finally {
                        setBusy(form, false);
                    }
                }
            );
        }

        const signupForm = get("signupForm");

        if (signupForm) {
            signupForm.addEventListener(
                "submit",
                async function (event) {
                    event.preventDefault();

                    const form = event.currentTarget;
                    const password = get("signupPassword").value;
                    const confirmation = get("signupConfirm").value;

                    showError("signupError", "");

                    if (password !== confirmation) {
                        showError(
                            "signupError",
                            "Passwords do not match."
                        );
                        return;
                    }

                    setBusy(form, true);

                    try {
                        const response = await api(
                            "POST",
                            "/auth/register",
                            {
                                full_name: get("signupName").value.trim(),
                                email: get("signupEmail").value.trim(),
                                password: password
                            }
                        );

                        window.location.href =
                            response.redirect || "/dashboard";

                    } catch (error) {
                        showError("signupError", error.message);

                    } finally {
                        setBusy(form, false);
                    }
                }
            );
        }
    }

    /* =====================================================
       EMPLOYEE DASHBOARD
       ===================================================== */

    if (page === "dashboard") {
        const recentList = get("recentList");

        if (recentList) {
            api("GET", "/proxy/leaves")

                .then(function (response) {
                    const leaves = response.leaves || [];

                    updateStatistics(leaves);

                    const recentLeaves = leaves.slice(0, 5);

                    recentList.innerHTML =
                        recentLeaves.length
                            ? createTable(recentLeaves)
                            : emptyState(
                                "Your leave requests will appear here."
                            );
                })

                .catch(function (error) {
                    recentList.textContent = error.message;
                });
        }
    }

    /* =====================================================
       APPLY LEAVE PAGE
       ===================================================== */

    if (page === "apply") {
        const applyForm = get("applyForm");

        function updateDayCount() {
            const start = get("startDate").value;
            const end = get("endDate").value;

            if (!start || !end) {
                get("dayCount").textContent =
                    "Choose your dates to see duration";

                return;
            }

            const days = Math.round(
                (Date.parse(end) - Date.parse(start)) /
                86400000
            ) + 1;

            if (days <= 0) {
                get("dayCount").textContent =
                    "End date must be on or after start date";

                return;
            }

            get("dayCount").textContent =
                `${days} calendar day${days === 1 ? "" : "s"} selected`;
        }

        if (applyForm) {
            ["startDate", "endDate"].forEach(function (id) {
                const element = get(id);

                if (element) {
                    element.addEventListener(
                        "change",
                        updateDayCount
                    );
                }
            });

            applyForm.addEventListener(
                "submit",
                async function (event) {
                    event.preventDefault();

                    const form = event.currentTarget;

                    showError("formError", "");

                    const data = {
                        leave_type: get("leaveType").value,
                        start_date: get("startDate").value,
                        end_date: get("endDate").value,
                        reason: get("reason").value.trim()
                    };

                    if (data.end_date < data.start_date) {
                        showError(
                            "formError",
                            "End date cannot be before start date"
                        );

                        return;
                    }

                    setBusy(form, true);

                    try {
                        await api(
                            "POST",
                            "/proxy/leaves",
                            data
                        );

                        window.location.href = "/requests";

                    } catch (error) {
                        showError(
                            "formError",
                            error.message
                        );

                    } finally {
                        setBusy(form, false);
                    }
                }
            );
        }
    }

    /* =====================================================
       LEAVE REQUESTS PAGE
       ===================================================== */

    if (page === "requests") {
        const requestTable = get("requestTable");
        const searchInput = get("searchInput");
        const statusFilter = get("statusFilter");
        const prevPage = get("prevPage");
        const nextPage = get("nextPage");
        const pageInfo = get("pageInfo");

        let allLeaves = [];
        let filteredLeaves = [];
        let currentPage = 1;

        const perPage = 8;

        function renderRequests() {
            if (!requestTable) {
                return;
            }

            const search = searchInput
                ? searchInput.value.toLowerCase()
                : "";

            const status = statusFilter
                ? statusFilter.value
                : "";

            filteredLeaves = allLeaves.filter(
                function (item) {
                    const matchesStatus =
                        !status || item.status === status;

                    const searchableValues = [
                        item.id,
                        item.employee_name,
                        item.leave_type,
                        item.reason,
                        item.admin_comment
                    ];

                    const matchesSearch =
                        searchableValues.some(function (value) {
                            return String(value || "")
                                .toLowerCase()
                                .includes(search);
                        });

                    return matchesStatus && matchesSearch;
                }
            );

            const maxPage = Math.max(
                1,
                Math.ceil(filteredLeaves.length / perPage)
            );

            currentPage = Math.min(
                currentPage,
                maxPage
            );

            const startIndex =
                (currentPage - 1) * perPage;

            const visibleLeaves = filteredLeaves.slice(
                startIndex,
                startIndex + perPage
            );

            requestTable.innerHTML =
                visibleLeaves.length
                    ? createTable(visibleLeaves, true)
                    : emptyState(
                        "No matching leave requests found."
                    );

            const firstItem = filteredLeaves.length
                ? startIndex + 1
                : 0;

            const lastItem = Math.min(
                currentPage * perPage,
                filteredLeaves.length
            );

            if (pageInfo) {
                pageInfo.textContent =
                    `${firstItem}${lastItem} of ${filteredLeaves.length}`;
            }

            if (prevPage) {
                prevPage.disabled = currentPage === 1;
            }

            if (nextPage) {
                nextPage.disabled = currentPage >= maxPage;
            }
        }

        async function reloadRequests() {
            if (!requestTable) {
                return;
            }

            try {
                const response = await api(
                    "GET",
                    "/proxy/leaves"
                );

                allLeaves = response.leaves || [];

                renderRequests();

            } catch (error) {
                requestTable.textContent = error.message;
            }
        }

        if (searchInput) {
            searchInput.addEventListener(
                "input",
                function () {
                    currentPage = 1;
                    renderRequests();
                }
            );
        }

        if (statusFilter) {
            statusFilter.addEventListener(
                "change",
                function () {
                    currentPage = 1;
                    renderRequests();
                }
            );
        }

        if (prevPage) {
            prevPage.addEventListener(
                "click",
                function () {
                    if (currentPage > 1) {
                        currentPage--;
                        renderRequests();
                    }
                }
            );
        }

        if (nextPage) {
            nextPage.addEventListener(
                "click",
                function () {
                    const maxPage = Math.max(
                        1,
                        Math.ceil(filteredLeaves.length / perPage)
                    );

                    if (currentPage < maxPage) {
                        currentPage++;
                        renderRequests();
                    }
                }
            );
        }

        /* Edit and cancel requests */

        if (requestTable) {
            requestTable.addEventListener(
                "click",
                async function (event) {
                    const editButton = event.target.closest(
                        "[data-edit]"
                    );

                    const deleteButton = event.target.closest(
                        "[data-delete]"
                    );

                    if (editButton) {
                        const leaveId = Number(
                            editButton.dataset.edit
                        );

                        const leave = allLeaves.find(
                            function (item) {
                                return item.id === leaveId;
                            }
                        );

                        const editDialog = get("editDialog");

                        if (!leave || !editDialog) {
                            return;
                        }

                        get("editId").value = leave.id;
                        get("editType").value = leave.leave_type;
                        get("editStart").value = leave.start_date;
                        get("editEnd").value = leave.end_date;
                        get("editReason").value = leave.reason;

                        showError("editError", "");

                        editDialog.showModal();
                    }

                    if (deleteButton) {
                        const confirmed = window.confirm(
                            "Cancel this pending request? This cannot be undone."
                        );

                        if (!confirmed) {
                            return;
                        }

                        try {
                            await api(
                                "DELETE",
                                "/proxy/leaves/" +
                                deleteButton.dataset.delete
                            );

                            showToast(
                                "Request cancelled successfully"
                            );

                            await reloadRequests();

                        } catch (error) {
                            showToast(error.message);
                        }
                    }
                }
            );
        }

        /* Save edited request */

        const editForm = get("editForm");

        if (editForm) {
            editForm.addEventListener(
                "submit",
                async function (event) {
                    event.preventDefault();

                    const form = event.currentTarget;

                    showError("editError", "");

                    const data = {
                        leave_type: get("editType").value,
                        start_date: get("editStart").value,
                        end_date: get("editEnd").value,
                        reason: get("editReason").value.trim()
                    };

                    if (data.end_date < data.start_date) {
                        showError(
                            "editError",
                            "End date cannot be before start date"
                        );

                        return;
                    }

                    setBusy(form, true);

                    try {
                        await api(
                            "PATCH",
                            "/proxy/leaves/" + get("editId").value,
                            data
                        );

                        closeDialogs();

                        showToast(
                            "Request updated successfully"
                        );

                        await reloadRequests();

                    } catch (error) {
                        showError(
                            "editError",
                            error.message
                        );

                    } finally {
                        setBusy(form, false);
                    }
                }
            );
        }

        reloadRequests();
    }

    /* =====================================================
       ADMIN DASHBOARD
       ===================================================== */

    if (page === "admin") {
        const approvalList = get("approvalList");
        const decisionForm = get("decisionForm");
        const decisionDialog = get("decisionDialog");

        async function reloadApprovals() {
            if (!approvalList) {
                return;
            }

            try {
                const response = await api(
                    "GET",
                    "/proxy/leaves"
                );

                const allLeaves = response.leaves || [];

                updateStatistics(allLeaves);

                const pendingLeaves = allLeaves.filter(
                    function (item) {
                        return item.status === "Pending";
                    }
                );

                const pendingCount = get("pendingCount");

                if (pendingCount) {
                    pendingCount.textContent =
                        pendingLeaves.length + " pending";
                }

                if (!pendingLeaves.length) {
                    approvalList.innerHTML =
                        emptyState(
                            "All caught up! There are no pending approvals."
                        );

                    return;
                }

                const rows = pendingLeaves.map(
                    function (item) {
                        return `
                            <tr>

                                <td>
                                    <strong>
                                        ${escapeHtml(item.employee_name)}
                                    </strong>
                                </td>

                                <td>
                                    ${escapeHtml(item.leave_type)}
                                </td>

                                <td>
                                    ${formatDate(item.start_date)}
                                    
                                    ${formatDate(item.end_date)}
                                </td>

                                <td>
                                    ${escapeHtml(item.reason)}
                                </td>

                                <td>
                                    <div class="row-actions">

                                        <button
                                            type="button"
                                            data-decide="${item.id}"
                                            data-status="Approved"
                                        >
                                             Approve
                                        </button>

                                        <button
                                            type="button"
                                            data-decide="${item.id}"
                                            data-status="Rejected"
                                        >
                                            � Reject
                                        </button>

                                    </div>
                                </td>

                            </tr>
                        `;
                    }
                ).join("");

                approvalList.innerHTML = `
                    <div class="table-wrap">

                        <table>

                            <thead>
                                <tr>
                                    <th>Employee</th>
                                    <th>Leave Type</th>
                                    <th>Dates</th>
                                    <th>Reason</th>
                                    <th>Decision</th>
                                </tr>
                            </thead>

                            <tbody>
                                ${rows}
                            </tbody>

                        </table>

                    </div>
                `;

            } catch (error) {
                approvalList.textContent = error.message;
            }
        }

        /* Open Admin decision dialog */

        if (approvalList && decisionDialog) {
            approvalList.addEventListener(
                "click",
                function (event) {
                    const button = event.target.closest(
                        "[data-decide]"
                    );

                    if (!button) {
                        return;
                    }

                    get("decisionId").value =
                        button.dataset.decide;

                    get("decisionStatus").value =
                        button.dataset.status;

                    get("decisionTitle").textContent =
                        button.dataset.status + " Request";

                    get("adminComment").value = "";

                    showError("decisionError", "");

                    decisionDialog.showModal();
                }
            );
        }

        /* Submit Admin approval or rejection */

        if (decisionForm) {
            decisionForm.addEventListener(
                "submit",
                async function (event) {
                    event.preventDefault();

                    const form = event.currentTarget;

                    setBusy(form, true);
                    showError("decisionError", "");

                    try {
                        await api(
                            "PATCH",
                            "/proxy/leaves/" +
                            get("decisionId").value +
                            "/decision",
                            {
                                status: get("decisionStatus").value,
                                admin_comment: get("adminComment").value
                            }
                        );

                        closeDialogs();

                        showToast(
                            "Decision saved successfully"
                        );

                        await reloadApprovals();

                    } catch (error) {
                        showError(
                            "decisionError",
                            error.message
                        );

                    } finally {
                        setBusy(form, false);
                    }
                }
            );
        }

        reloadApprovals();
    }

})();