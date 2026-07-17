// Compartilhada entre chamadas concorrentes: evita que duas requisições que
// expiram ao mesmo tempo disparem dois refresh simultâneos. Como o backend
// gira o refresh token a cada uso (ROTATE_REFRESH_TOKENS), um segundo refresh
// em paralelo usaria um token já invalidado pelo primeiro e falharia.
let refreshPromise = null;

function refreshAccessToken() {
    if (!refreshPromise) {
        refreshPromise = fetch("/accounts/auth/refresh/", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            credentials: "include",
        }).finally(() => {
            refreshPromise = null;
        });
    }

    return refreshPromise;
}

async function apiFetch(url, options = {}) {
    options.headers = {
        ...options.headers
    };

    options.credentials = "include";

    if (!(options.body instanceof FormData)) {
        options.headers["Content-Type"] = "application/json";
    }

    let response = await fetch(url, options);

    if (response.status === 401) {
        const refreshResponse = await refreshAccessToken();

        if (!refreshResponse.ok) {
            window.location.href = "/";
            throw new Error('{"detail":"Sessão expirada."}');
        }

        response = await fetch(url, options);
    }

    let data;
    try {
        data = await response.json();
    } catch (error) {
        data = null;
    }

    if (!response.ok) {
        throw new Error(JSON.stringify(data));
    }

    return data;
}
