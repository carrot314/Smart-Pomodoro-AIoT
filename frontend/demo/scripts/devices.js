/**
 * devices.js - 裝置管理核心邏輯 (靜態 Demo 版)
 */

document.addEventListener('DOMContentLoaded', () => {
    
    let pairedDevices = [
        {
            id: "ESP32-9A4B",
            device_name: "工作桌 ESP32 番茄鐘",
            device_type: "ESP32 Pomodoro",
            is_online: true,
            is_active: true
        }
    ];
    let pendingDevices = []; 
    let isSearching = false;

    const UIManager = {
        containers: {
            pending: document.getElementById('pending-devices-list'),
            paired: document.getElementById('paired-devices-list'),
            statPaired: document.getElementById('stat-paired-count'),
            statPending: document.getElementById('stat-pending-count'),
            statTotal: document.getElementById('stat-total-count'),
            searchBtn: document.getElementById('search-toggle-btn')
        },

        init() {
            if (this.containers.searchBtn) {
                this.containers.searchBtn.addEventListener('click', () => this.handleToggleSearch());
            }
            this.refreshUI();
        },

        updateSearchBtnUI(searching) {
            if (!this.containers.searchBtn) return;
            if (searching) {
                this.containers.searchBtn.textContent = '停止搜尋';
                this.containers.searchBtn.classList.replace('bg-blue', 'bg-gray');
            } else {
                this.containers.searchBtn.textContent = '啟動搜尋';
                this.containers.searchBtn.classList.replace('bg-gray', 'bg-blue');
            }
        },

        handleToggleSearch() {
            isSearching = !isSearching;
            this.updateSearchBtnUI(isSearching);
            if (isSearching) {
                // 模擬搜尋到一個裝置
                setTimeout(() => {
                    if (isSearching) {
                        pendingDevices = [{
                            chip_id: "ESP32-DUMMY",
                            device_name: "客廳 ESP32",
                            device_type: "ESP32 Pomodoro",
                            ip: "192.168.1.105"
                        }];
                        this.refreshUI();
                    }
                }, 2000);
            } else {
                pendingDevices = [];
            }
            this.refreshUI();
        },

        refreshUI() {
            const pairedCount = pairedDevices.length;
            const pendingCount = pendingDevices.length;
            if (this.containers.statPaired) this.containers.statPaired.textContent = pairedCount;
            if (this.containers.statPending) this.containers.statPending.textContent = pendingCount;
            if (this.containers.statTotal) this.containers.statTotal.textContent = pairedCount + pendingCount;
            this.renderPairedList();
            this.renderPendingList();
        },

        renderPairedList() {
            const container = this.containers.paired;
            if (!container) return;
            container.innerHTML = '';
            if (pairedDevices.length === 0) {
                container.innerHTML = `<p style="grid-column: 1/-1; text-align: center; color: var(--text-secondary); padding: 20px;">暫無已配對裝置</p>`;
                return;
            }
            pairedDevices.forEach(device => {
                const card = this.createPairedCard(device);
                container.appendChild(card);
            });
        },

        renderPendingList() {
            const container = this.containers.pending;
            if (!container) return;
            container.innerHTML = '';
            if (pendingDevices.length === 0) {
                const msg = isSearching ? '正在搜尋附近的裝置...' : '點擊「啟動搜尋」來尋找附近的裝置';
                container.innerHTML = `<p style="grid-column: 1/-1; text-align: center; color: var(--text-secondary); padding: 20px;">${msg}</p>`;
                return;
            }
            pendingDevices.forEach(device => {
                const card = this.createPendingCard(device);
                container.appendChild(card);
            });
        },

        createPairedCard(device) {
            const div = document.createElement('div');
            div.className = `device-card card-green`;
            div.innerHTML = `
                <div class="device-header">
                    <h4 class="device-name">
                        <span class="name-text">${device.device_name}</span>
                        <div class="flex gap-2">
                             <button class="btn-edit" title="編輯名稱"><i class="fa-solid fa-pen"></i></button>
                             <button class="btn-delete text-red-500" title="刪除裝置"><i class="fa-solid fa-trash"></i></button>
                        </div>
                    </h4>
                    <p>${device.device_type} (ID: ${device.id})</p>
                </div>
                <div class="device-body">
                    <div class="device-row">
                        <span class="label">狀態</span>
                        <span class="badge bg-green"><i class="fa-solid fa-wifi"></i> 運作中</span>
                    </div>
                </div>
            `;
            return div;
        },

        createPendingCard(device) {
            const div = document.createElement('div');
            div.className = `device-card card-blue`;
            div.innerHTML = `
                <div class="device-header">
                    <h4 class="device-name">${device.device_name}</h4>
                    <p>${device.device_type} (Chip ID: ${device.chip_id})</p>
                </div>
                <div class="device-body">
                    <div class="device-row">
                        <span class="label">IP 位址</span>
                        <span class="value">${device.ip}</span>
                    </div>
                </div>
                <button class="btn-pair bg-blue w-full mt-4">配對並新增</button>
            `;
            div.querySelector('.btn-pair').addEventListener('click', () => {
                pairedDevices.push({
                    id: device.chip_id,
                    device_name: device.device_name,
                    device_type: device.device_type,
                    is_online: true
                });
                pendingDevices = [];
                this.refreshUI();
            });
            return div;
        }
    };

    UIManager.init();
});
