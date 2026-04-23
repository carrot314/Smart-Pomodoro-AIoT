/**
 * auth.js - 登入/註冊邏輯 (靜態 Demo 版)
 */
document.addEventListener('DOMContentLoaded', () => {
    const loginForm = document.getElementById('login');
    const registerForm = document.getElementById('register');
    const modal = document.getElementById('auth-modal');
    const modalForms = document.querySelectorAll('.auth-modal-form');
    
    // 模擬登入
    loginForm?.addEventListener('submit', (e) => {
        e.preventDefault();
        const msg = document.getElementById('login-message');
        if (msg) msg.textContent = '登入中...';
        
        setTimeout(() => {
            window.location.href = 'dashboard.html';
        }, 800);
    });

    // 模擬註冊
    registerForm?.addEventListener('submit', (e) => {
        e.preventDefault();
        const msg = document.getElementById('register-message');
        if (msg) msg.textContent = '註冊成功，請登入...';
        
        setTimeout(() => {
            closeModal();
        }, 1500);
    });

    // 切換 Modal
    document.querySelectorAll('[data-auth-open]').forEach(btn => {
        btn.addEventListener('click', () => {
            const panelId = btn.getAttribute('data-auth-open');
            openModal(panelId);
        });
    });

    document.querySelectorAll('[data-auth-close]').forEach(btn => {
        btn.addEventListener('click', closeModal);
    });

    function openModal(panelId) {
        modal?.classList.add('is-open');
        modalForms.forEach(f => {
            f.classList.toggle('is-active', f.getAttribute('data-auth-panel') === panelId);
        });
    }

    function closeModal() {
        modal?.classList.remove('is-open');
    }
});
