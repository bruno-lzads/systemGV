document.addEventListener("DOMContentLoaded", function () {
    const sidebar = document.getElementById("sidebar");
    const toggleBtn = document.getElementById("sidebar-toggle");
    const toggleIcon = document.getElementById("toggle-icon");

    const tooltipCollapsedTriggerList = document.querySelectorAll('.tooltip-collapsed')

    
    // Seleciona todos os elementos com gatilho de tooltip
    const tooltipTriggerList = document.querySelectorAll('[data-bs-toggle="tooltip"]');



    tooltipTriggerList.forEach(item => {
        item.addEventListener("click", () =>{
            tooltipTriggerList.forEach(i => i.classList.remove('active'));
            item.classList.add('active');
        });
    });
    
    // Inicializa os tooltips do Bootstrap
    const tooltipList = [...tooltipTriggerList].map(tooltipTriggerEl => {
        return new bootstrap.Tooltip(tooltipTriggerEl, {
            customClass: 'custom-tooltip',
            trigger: 'hover'
        });
    });

    // Inicializa os tooltips do Bootstrap para botões com collapse
    const tooltipCollapsedList = [...tooltipCollapsedTriggerList].map(tooltipTriggerEl => {
        return new bootstrap.Tooltip(tooltipTriggerEl, {
            customClass: 'custom-tooltip',
            trigger: 'hover'
        });
    });

    // Função para ligar/desligar tooltips dependendo do estado da sidebar
    function toggleTooltips(isCollapsed) {
        tooltipList.forEach(tooltip => {
            if (isCollapsed) {
                tooltip.enable(); // Ativa os tooltips se estiver fechada
            } else {
                tooltip.disable(); // Desativa os tooltips se estiver aberta
                tooltip.hide();    // Força o fechamento caso algum esteja aberto
            }
        });
        tooltipCollapsedList.forEach(tooltip => {
            if (isCollapsed) {
                tooltip.enable(); // Ativa os tooltips se estiver fechada
            } else {
                tooltip.disable(); // Desativa os tooltips se estiver aberta
                tooltip.hide();    // Força o fechamento caso algum esteja aberto
            }
        });
    }

    // Inicialização padrão: Sidebar aberta, então tooltips começam desativados
    toggleTooltips(sidebar.classList.contains("collapsed"));

    // Evento de clique no botão de fechar/abrir
    toggleBtn.addEventListener("click", function () {
        sidebar.classList.toggle("collapsed");
        
        // Altera o ícone da seta
        if (sidebar.classList.contains("collapsed")) {
            toggleIcon.classList.replace("bi-chevron-left", "bi-chevron-right");
            toggleTooltips(true);
        } else {
            toggleIcon.classList.replace("bi-chevron-right", "bi-chevron-left");
            toggleTooltips(false);
        }
    });

});

const btnLogout = document.getElementById('btn-logout-user').addEventListener("click", logout);

async function logout() {
    try {
        const response = await fetch("http://127.0.0.1:8000/accounts/auth/logout/", {
        method: "POST",
        credentials: "include",
    });

    } finally {
        window.location.href = "/";
    }
}