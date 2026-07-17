const AVATAR_COLORS = [
    "#2563EB",
    "#059669",
    "#DC2626",
    "#EA580C",
    "#7C3AED",
    "#0891B2",
    "#BE123C",
    "#CA8A04",
];

function getInitials(fullName) {
    if (!fullName) return "?";

    const names = fullName.trim().split(/\s+/);

    if (names.length === 1) return names[0][0].toUpperCase();

    return `${names[0][0]}${names[names.length - 1][0]}`.toUpperCase();
}

function getAvatarColor(fullName) {
    const name = fullName || "User";

    let hash = 0;
    for (let i = 0; i < name.length; i++) {
        hash = name.charCodeAt(i) + ((hash << 5) - hash);
    }

    return AVATAR_COLORS[Math.abs(hash) % AVATAR_COLORS.length];
}

// Renderiza a foto do usuário dentro de "container" ou, na ausência dela,
// um círculo colorido com as iniciais (estilo Teams).
// "size" (px) é aplicado direto via inline style no container para garantir
// um quadrado perfeito, independente de qualquer regra externa de CSS/flex.
function renderAvatar(container, { photoUrl, fullName, size } = {}) {
    if (!container) return;

    if (size) {
        container.style.width = `${size}px`;
        container.style.height = `${size}px`;
        container.style.minWidth = `${size}px`;
        container.style.minHeight = `${size}px`;
    }

    container.innerHTML = "";

    if (photoUrl) {
        const img = document.createElement("img");
        img.src = photoUrl;
        img.alt = fullName || "Avatar";
        img.className = "avatar-img";
        img.style.width = "100%";
        img.style.height = "100%";
        img.style.objectFit = "cover";
        img.style.display = "block";
        container.appendChild(img);
        return;
    }

    const placeholder = document.createElement("div");
    placeholder.className = "avatar-img avatar-placeholder";
    placeholder.style.width = "100%";
    placeholder.style.height = "100%";
    placeholder.style.backgroundColor = getAvatarColor(fullName);
    placeholder.textContent = getInitials(fullName);
    container.appendChild(placeholder);
}

// Extrai uma mensagem legível a partir do Error lançado por apiFetch
// (cujo .message é o corpo JSON do erro serializado como string).
function extractErrorMessage(error, fallback = "Ocorreu um erro inesperado.") {
    if (!error || !error.message) return fallback;

    try {
        const data = JSON.parse(error.message);

        if (!data) return fallback;

        if (typeof data.detail === "string") return data.detail;

        if (typeof data === "object") {
            const parts = Object.entries(data).map(([field, msgs]) => {
                const text = Array.isArray(msgs) ? msgs.join(", ") : msgs;
                return field === "non_field_errors" ? text : `${field}: ${text}`;
            });

            if (parts.length) return parts.join("\n");
        }
    } catch (e) {
        // corpo não era JSON válido, usa a mensagem padrão
    }

    return fallback;
}

// Formata progressivamente um telefone brasileiro: (XX) XXXX-XXXX (fixo)
// ou (XX) XXXXX-XXXX (celular), conforme a quantidade de dígitos digitados.
function formatPhoneNumber(rawValue) {
    const digits = (rawValue || "").replace(/\D/g, "").slice(0, 11);

    if (!digits) return "";
    if (digits.length <= 2) return `(${digits}`;

    const ddd = digits.slice(0, 2);
    const rest = digits.slice(2);

    if (rest.length <= 4) return `(${ddd}) ${rest}`;

    if (digits.length <= 10) {
        return `(${ddd}) ${rest.slice(0, 4)}-${rest.slice(4, 8)}`;
    }

    return `(${ddd}) ${rest.slice(0, 5)}-${rest.slice(5, 9)}`;
}

function mostrarMensagem(msg, tipo="") {
    const toast = document.createElement("div");

    toast.className = `toast align-items-center text-bg-${tipo} border-0 position-fixed bottom-0 end-0 m-3 show`;

    toast.innerHTML = `
        <div class="d-flex">
            <div class="toast-body">
                ${msg}
            </div>
        </div>
    `;

    document.body.appendChild(toast);

    setTimeout(() => toast.remove(), 5000);
}