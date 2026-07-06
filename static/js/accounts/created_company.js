async function createdCompany() {
    const form = document.getElementById('form-created-company');
    const btn = document.querySelector("button[type='submit']");
    const getValue = (id) => document.getElementById(id).value.trim();

    const data = {
        'email': getValue("id_email"),
        'password': getValue("id_password"),
        'password_confirm': getValue("id_password_confirm"),
        'name_company': getValue("id_name_company"),
        'first_name': getValue("id_first_name"),
        'last_name': getValue("id_last_name")
    };

    try {
        btn.disabled = true;

        let response = await fetch('/accounts/api/v1/create-company/', {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify(data)
        });

        const result = await response.json();

        if (!response.ok) {
            const errors = Object.entries(result).map(
                ([field, msgs]) => `${field}: ${msgs.join(', ')}`
            ).join('\n');
            
            throw new Error(errors);
        }

        mostrarMensagem('Cadastro realizado! Redirecionando...', 'success');

        form.reset();

        setTimeout(() => {
            window.location.href = "/";
        }, 5000);



    } catch (error) {
        console.log("Erro ao criar usuário,", error);
        mostrarMensagem(error.message, 'danger');
    } finally {
        btn.disabled = false;
    }
}