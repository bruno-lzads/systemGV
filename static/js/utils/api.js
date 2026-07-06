async function apiFetch(url, options = {}) {
    options.headers = {
        ...options.headers
    };

    options.credentials = "include";

    if (!(options.body instanceof FormData)) {
        options.headers["Content-Type"] = "application/json";
    }

    let response = await fetch(url, options);

    let data;
    try {
        data = await response.json();
    } catch (error) {
        data = null;
    }

    if (response.status === 401) {
        const refreshResponse = await fetch("http://127.0.0.1:8000/accounts/auth/refresh/", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            credentials: "include"
        });

        if (refreshResponse.ok) {
            response = await fetch(url, options);

            try {
                data = await response.json();
            } catch (error) {
                data = null;
            }
        } else {
            window.location.href = "/"
        }
    }

    if (!response.ok) {
        throw new Error(JSON.stringify(data));
    }

    return data;
}