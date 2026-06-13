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