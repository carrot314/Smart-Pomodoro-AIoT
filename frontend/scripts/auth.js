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
        const endpoint = form.dataset.authEndpoint;
        const submitButton = form.querySelector('[type="submit"]');
        const defaultButtonText = submitButton?.textContent || '';

        setMessage(form, '資料送出中...');
        if (submitButton) {
            submitButton.disabled = true;
            submitButton.textContent = '處理中...';
        }

        try {
            const response = await fetch(endpoint, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(getPayload(form)),
            });

            const data = await response.json().catch(() => ({}));

            if (!response.ok || data.success === false) {
                throw new Error(data.message || '資料驗證失敗，請確認後再送出。');
            }

            if (form.id === 'forgot-password') {
                setMessage(form, data.message || '重設密碼連結已送出，請前往信箱確認。', 'is-success');
                return;
            }

            window.location.href = data.redirect || dashboardUrl;
        } catch (error) {
            setMessage(form, error.message || '目前無法連線到後端服務。', 'is-error');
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
