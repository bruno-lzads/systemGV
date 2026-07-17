document.addEventListener("DOMContentLoaded", init);

function init() {
    // Independentes: uma falhar não deve impedir a outra de preencher a sidebar.
    carregarDadosCompany().catch((error) => console.error("Erro ao carregar empresa:", error));
    carregarDadosProfile().catch((error) => console.error("Erro ao carregar perfil:", error));
}

async function carregarDadosCompany() {
    const companyName = document.getElementById('company-name');
    if (!companyName) return; // página sem sidebar (login, cadastro)

    const dados = await apiFetch("/accounts/home-admin/", {
        method: "GET",
        credentials: "include",
    });

    companyName.innerText = dados.company || "Sem empresa";
}

async function carregarDadosProfile() {
    const userName = document.getElementById('user-name');
    if (!userName) return; // página sem sidebar (login, cadastro)

    const dados = await apiFetch("/accounts/profile/", {
        credentials: "include",
    });

    const userJobTitle = document.getElementById('user-job-title');
    const userAvatar = document.getElementById('user-avatar');

    userName.innerText = dados.full_name;
    if (userJobTitle) userJobTitle.innerText = dados.job_title;
    if (userAvatar) renderAvatar(userAvatar, { photoUrl: dados.photo, fullName: dados.full_name, size: 45 });
}