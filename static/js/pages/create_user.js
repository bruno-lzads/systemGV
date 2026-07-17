document.addEventListener("DOMContentLoaded", () => {
    loadCompanyName();
    setupCreateUserForm();
});

async function loadCompanyName() {
    const companyInput = document.getElementById("id_company");
    if (!companyInput) return;

    try {
        const dados = await apiFetch("/accounts/home-admin/", {
            method: "GET",
            credentials: "include",
        });

        companyInput.value = dados.company || "Sem empresa";
    } catch (error) {
        console.error(error);
        companyInput.value = "Sem empresa";
    }
}

function setupCreateUserForm() {
    const form = document.getElementById("form-create-user");

    form.addEventListener("submit", async (e) => {
        e.preventDefault();

        const btn = form.querySelector("button[type='submit']");
        const getValue = (id) => document.getElementById(id).value.trim();

        const password = getValue("id_password");
        const passwordConfirm = getValue("id_password_confirm");
        const group = getValue("id_group");

        if (password !== passwordConfirm) {
            mostrarMensagem("As senhas não coincidem.", "danger");
            return;
        }

        if (!group) {
            mostrarMensagem("Selecione um perfil de acesso.", "danger");
            return;
        }

        const payload = {
            first_name: getValue("id_first_name"),
            last_name: getValue("id_last_name"),
            email: getValue("id_email"),
            password: password,
            password_confirm: passwordConfirm,
            group: group,
        };

        try {
            btn.disabled = true;

            await apiFetch("/accounts/api/v1/create-user/", {
                method: "POST",
                body: JSON.stringify(payload),
            });

            mostrarMensagem("Usuário cadastrado com sucesso!", "success");

            form.reset();
            loadCompanyName();
        } catch (error) {
            console.error(error);
            mostrarMensagem(extractErrorMessage(error, "Não foi possível cadastrar o usuário."), "danger");
        } finally {
            btn.disabled = false;
        }
    });
}
