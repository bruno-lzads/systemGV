const MAX_PHOTO_SIZE_MB = 5;

document.addEventListener("DOMContentLoaded", () => {
    dataProfile();
    setupProfileForm();
    setupPhotoActions();
    setupPhoneMask();
});

function setupPhoneMask() {
    const input = document.getElementById("id_phone_number");
    if (!input) return;

    input.addEventListener("input", () => {
        const cursorAtEnd = input.selectionStart === input.value.length;
        input.value = formatPhoneNumber(input.value);

        if (cursorAtEnd) {
            input.selectionStart = input.selectionEnd = input.value.length;
        }
    });
}

async function dataProfile() {
    const fullName = document.getElementById("id_full_name");
    const birthDate = document.getElementById("id_birth_date");
    const jobTitle = document.getElementById("id_job_title");
    const phoneNumber = document.getElementById("id_phone_number");
    const department = document.getElementById("id_department");
    const bio = document.getElementById("id_bio");
    const avatar = document.getElementById("profile-avatar");

    try {
        const dados = await apiFetch("/accounts/profile/", {
            credentials: "include",
        });

        fullName.value = dados.full_name || "";
        birthDate.value = dados.birth_date || "";
        jobTitle.value = dados.job_title || "";
        phoneNumber.value = formatPhoneNumber(dados.phone_number || "");
        department.value = dados.department || "";
        bio.value = dados.bio || "";

        renderAvatar(avatar, { photoUrl: dados.photo, fullName: dados.full_name, size: 220 });
    } catch (error) {
        console.error(error);
        mostrarMensagem(extractErrorMessage(error, "Não foi possível carregar seus dados."), "danger");
    }
}

function setupProfileForm() {
    const form = document.getElementById("edit-profile-personal");

    form.addEventListener("submit", async (e) => {
        e.preventDefault();

        const btn = form.querySelector("button[type='submit']");
        const getValue = (id) => document.getElementById(id).value.trim();

        const payload = {
            full_name: getValue("id_full_name"),
            phone_number: getValue("id_phone_number"),
            birth_date: getValue("id_birth_date") || null,
            job_title: getValue("id_job_title"),
            department: getValue("id_department"),
            bio: getValue("id_bio"),
        };

        try {
            btn.disabled = true;

            await apiFetch("/accounts/profile/", {
                method: "PATCH",
                body: JSON.stringify(payload),
            });

            mostrarMensagem("Perfil atualizado com sucesso!", "success");
        } catch (error) {
            console.error(error);
            mostrarMensagem(extractErrorMessage(error, "Não foi possível salvar as alterações."), "danger");
        } finally {
            btn.disabled = false;
        }
    });
}

function setupPhotoActions() {
    const input = document.getElementById("id_photo");
    const uploadBtn = document.getElementById("uploadPhoto");
    const removeBtn = document.getElementById("removePhoto");
    const avatar = document.getElementById("profile-avatar");

    uploadBtn.addEventListener("click", () => input.click());

    input.addEventListener("change", async () => {
        if (!input.files.length) return;

        const file = input.files[0];

        if (!file.type.startsWith("image/")) {
            mostrarMensagem("Selecione um arquivo de imagem válido.", "danger");
            input.value = "";
            return;
        }

        if (file.size > MAX_PHOTO_SIZE_MB * 1024 * 1024) {
            mostrarMensagem(`A imagem deve ter no máximo ${MAX_PHOTO_SIZE_MB}MB.`, "danger");
            input.value = "";
            return;
        }

        const formData = new FormData();
        formData.append("photo", file);

        try {
            const dados = await apiFetch("/accounts/profile/", {
                method: "PATCH",
                body: formData,
            });

            renderAvatar(avatar, { photoUrl: dados.photo, fullName: dados.full_name, size: 220 });
            mostrarMensagem("Foto atualizada com sucesso!", "success");
        } catch (error) {
            console.error(error);
            mostrarMensagem(extractErrorMessage(error, "Não foi possível atualizar a foto."), "danger");
        } finally {
            input.value = "";
        }
    });

    removeBtn.addEventListener("click", async () => {
        try {
            const dados = await apiFetch("/accounts/profile/", {
                method: "PATCH",
                body: JSON.stringify({ photo: null }),
            });

            renderAvatar(avatar, { photoUrl: null, fullName: dados.full_name, size: 220 });
            mostrarMensagem("Foto removida.", "success");
        } catch (error) {
            console.error(error);
            mostrarMensagem(extractErrorMessage(error, "Não foi possível remover a foto."), "danger");
        }
    });
}
