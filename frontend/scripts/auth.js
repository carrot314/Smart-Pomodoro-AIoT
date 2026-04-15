document.addEventListener('DOMContentLoaded', () => {
    const modal = document.getElementById('auth-modal');
    const modalForms = document.querySelectorAll('[data-auth-panel]');
    const openButtons = document.querySelectorAll('[data-auth-open]');
    const closeButtons = document.querySelectorAll('[data-auth-close]');
    const dashboardUrl = 'dashboard.html';

    function setMessage(form, text, type = '') {
        const message = form.querySelector('.auth-message');
        if (!message) return;

        message.textContent = text;
        message.classList.remove('is-error', 'is-success');
        if (type) {
            message.classList.add(type);
        }
    }

    function openPanel(panelName) {
        if (!modal) return;

        modalForms.forEach((form) => {
            const isActive = form.dataset.authPanel === panelName;
            form.classList.toggle('is-active', isActive);
            if (isActive) {
                setMessage(form, '');
                const firstInput = form.querySelector('input');
                window.setTimeout(() => firstInput?.focus(), 50);
            }
        });

        modal.classList.add('is-open');
        modal.setAttribute('aria-hidden', 'false');
        window.location.hash = panelName;
    }

    function closeModal() {
        if (!modal) return;

        modal.classList.remove('is-open');
        modal.setAttribute('aria-hidden', 'true');
        modalForms.forEach((form) => form.classList.remove('is-active'));

        if (window.location.hash === '#register' || window.location.hash === '#forgot-password') {
            history.replaceState(null, '', window.location.pathname);
        }
    }

    function getPayload(form) {
        return Object.fromEntries(new FormData(form).entries());
    }

    async function submitAuthForm(form) {
        const path = form.dataset.authEndpoint;
        const submitButton = form.querySelector('[type="submit"]');
        const defaultButtonText = submitButton?.textContent || '';

        if (!path) {
            setMessage(form, '後端目前尚未提供忘記密碼 API，暫時無法送出。', 'is-error');
            return;
        }

        setMessage(form, '資料送出中...');
        if (submitButton) {
            submitButton.disabled = true;
            submitButton.textContent = '處理中...';
        }

        try {
            const data = await window.apiFetch(path, {
                method: 'POST',
                body: JSON.stringify(getPayload(form)),
            });

            if (!data) return; // apiFetch handles 401/403

            // 如果是忘記密碼
            if (form.id === 'forgot-password') {
                setMessage(form, data.message || '重設連結已送出', 'is-success');
                return;
            }

            // 登入或註冊成功，儲存資料
            // 登入回傳: { expiry, token, user: { ... } }
            // 註冊回傳: { token, user: { ... } }
            if (data.token) {
                localStorage.setItem('smartPomodoroToken', data.token);
                if (data.user) {
                    localStorage.setItem('smartPomodoroUser', JSON.stringify(data.user));
                }
                if (data.expiry) {
                    localStorage.setItem('smartPomodoroTokenExpiry', data.expiry);
                }

                setMessage(form, '成功！正在跳轉...', 'is-success');
                window.setTimeout(() => {
                    window.location.href = dashboardUrl;
                }, 500);
            } else {
                setMessage(form, data.message || '操作成功', 'is-success');
            }
        } catch (error) {
            setMessage(form, error.message || '連線失敗', 'is-error');
        } finally {
            if (submitButton) {
                submitButton.disabled = false;
                submitButton.textContent = defaultButtonText;
            }
        }
    }

    openButtons.forEach((button) => {
        button.addEventListener('click', () => openPanel(button.dataset.authOpen));
    });

    closeButtons.forEach((button) => {
        button.addEventListener('click', closeModal);
    });

    document.addEventListener('keydown', (event) => {
        if (event.key === 'Escape') {
            closeModal();
        }
    });

    document.querySelectorAll('[data-auth-endpoint]').forEach((form) => {
        form.addEventListener('submit', (event) => {
            event.preventDefault();
            submitAuthForm(form);
        });
    });

    if (window.location.pathname.endsWith('register.html') || window.location.hash === '#register') {
        openPanel('register');
    }

    if (window.location.hash === '#forgot-password') {
        openPanel('forgot-password');
    }
});
