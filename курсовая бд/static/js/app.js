/* Shared JSON API and token refresh. */
window.Site = (() => {
    let refreshPromise;
    function errorText(data) {
        if (typeof data === 'string') return data;
        if (Array.isArray(data)) return data.map(errorText).join(' ');
        return Object.values(data || {}).map(errorText).join(' ') || 'Не удалось выполнить запрос.';
    }
    async function refresh() {
        if (!refreshPromise) refreshPromise = (async () => {
            const token = localStorage.getItem('refresh');
            if (!token) return false;
            try {
                const response = await fetch('/api/auth/token/refresh/', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({refresh:token})});
                const data = await response.json();
                if (!response.ok) return false;
                localStorage.setItem('access', data.access);
                if (data.refresh) localStorage.setItem('refresh', data.refresh);
                return true;
            } catch { return false; }
        })().finally(() => { refreshPromise = null; });
        return refreshPromise;
    }
    async function request(url, {method='GET', data, auth=false} = {}, retry=true) {
        const headers = {'Content-Type':'application/json'};
        if (auth && localStorage.getItem('access')) headers.Authorization = 'Bearer ' + localStorage.getItem('access');
        let response;
        try { response = await fetch(url, {method, headers, ...(data ? {body:JSON.stringify(data)} : {})}); }
        catch { throw new Error('Нет соединения с сервером. Попробуйте ещё раз.'); }
        if (response.status === 401 && auth && retry && await refresh()) return request(url,{method,data,auth},false);
        const result = await response.json().catch(() => ({}));
        if (!response.ok) {
            const error = new Error(response.status === 401 ? 'Войдите в аккаунт, чтобы продолжить.' : errorText(result));
            error.status = response.status;
            throw error;
        }
        return result;
    }
    function nextPath() {
        const next = new URLSearchParams(location.search).get('next');
        return ['/applications/create/', '/profile/'].includes(next) ? next : '/profile/';
    }
    const money = value => new Intl.NumberFormat('ru-RU',{style:'currency',currency:'RUB',maximumFractionDigits:2}).format(Number(value));
    return {request, errorText, nextPath, money};
})();
