const SIDEBAR_COLLAPSED_KEY = "sidebar-collapsed";

document.addEventListener("DOMContentLoaded", () => {
    setupSidebarToggle();
    setupLogout();
});

function setupSidebarToggle() {
    const sidebar = document.getElementById("sidebar");
    const toggleBtn = document.getElementById("sidebar-toggle");
    const toggleIcon = document.getElementById("toggle-icon");

    // Páginas sem sidebar (ex: login, cadastro) não têm esses elementos.
    if (!sidebar || !toggleBtn || !toggleIcon) return;

    // Gatilhos de tooltip "normais" (nav-links) e os que usam data-bs-toggle="collapse"
    // (ex: Cadastros, Sair), que também precisam de tooltip quando a sidebar fecha.
    const tooltipTriggerList = document.querySelectorAll('[data-bs-toggle="tooltip"]');
    const tooltipCollapsedTriggerList = document.querySelectorAll('.tooltip-collapsed');

    tooltipTriggerList.forEach((item) => {
        item.addEventListener("click", () => {
            tooltipTriggerList.forEach((i) => i.classList.remove("active"));
            item.classList.add("active");
        });
    });

    const allTooltips = [
        ...[...tooltipTriggerList].map((el) => new bootstrap.Tooltip(el, { customClass: "custom-tooltip", trigger: "hover" })),
        ...[...tooltipCollapsedTriggerList].map((el) => new bootstrap.Tooltip(el, { customClass: "custom-tooltip", trigger: "hover" })),
    ];

    function toggleTooltips(isCollapsed) {
        allTooltips.forEach((tooltip) => {
            if (isCollapsed) {
                tooltip.enable(); // Sidebar fechada: só ícones, então o tooltip explica cada item
            } else {
                tooltip.disable(); // Sidebar aberta: o texto já é visível, tooltip não é necessário
                tooltip.hide();
            }
        });
    }

    function setCollapsed(isCollapsed) {
        sidebar.classList.toggle("collapsed", isCollapsed);
        toggleIcon.classList.toggle("bi-chevron-left", !isCollapsed);
        toggleIcon.classList.toggle("bi-chevron-right", isCollapsed);
        toggleTooltips(isCollapsed);
        localStorage.setItem(SIDEBAR_COLLAPSED_KEY, isCollapsed ? "1" : "0");
    }

    // Mantém o estado (aberta/fechada) entre navegações, já que cada página é um load completo.
    setCollapsed(localStorage.getItem(SIDEBAR_COLLAPSED_KEY) === "1");

    toggleBtn.addEventListener("click", () => {
        setCollapsed(!sidebar.classList.contains("collapsed"));
    });
}

function setupLogout() {
    const btnLogout = document.getElementById("btn-logout-user");
    if (!btnLogout) return;

    btnLogout.addEventListener("click", logout);
}

async function logout() {
    try {
        await fetch("/accounts/auth/logout/", {
            method: "POST",
            credentials: "include",
        });
    } finally {
        window.location.href = "/";
    }
}
