document.addEventListener("DOMContentLoaded", init);

async function init() {
    await carregarDadosCompany();
    await carregarDadosProfile();
}

async function carregarDadosCompany() {
    const dados = await apiFetch("http://127.0.0.1:8000/accounts/home-admin/", {
        method: "GET",
        // credentials: "include",
    });
    console.log(dados);
    // document.getElementById('logo-text').innerText = dados.company;
}

async function carregarDadosProfile() {
    const dados = await apiFetch("http://127.0.0.1:8000/accounts/home-admin/", {
        method: "GET",
        credentials: "include",
    });
    // console.log(dados);
    // document.getElementById('logo-text').innerText = dados.company;
}


