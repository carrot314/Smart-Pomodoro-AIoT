/**
 * devices.js - 裝置管理核心邏輯
 * 包含動態渲染、裝置連線 (API 對接) 與狀態持久化
 */

document.addEventListener('DOMContentLoaded', () => {
    
    // --- 1. 資料模型與模擬數據 ---
    let devices = [];
    const STORAGE_KEY = 'smart_pomodoro_devices';

    const defaultDevices = [
        { id: 'esp32_01', name: 'ESP32-A1B2C3', model: 'ESP32 DevKit', status: 'pending', ip: 'A1:B2:C3:D4:E5:F6', isPaired: false },
        { id: 'arduino_02', name: 'Arduino-X7Y8Z9', model: 'Arduino Nano', status: 'pending', ip: 'X7:Y8:Z9:A1:B2:C3', isPaired: false },
        { id: 'esp32_main', name: 'ESP32 主裝置', model: 'ESP32 DevKit', status: 'pending', ip: 'AA:BB:CC:DD:EE:FF', isPaired: false },
        { id: 'esp32_light', name: 'ESP32 燈光控制', model: 'ESP32 Mini', status: 'pending', ip: '11:22:33:44:55:66', isPaired: false },
        { id: 'arduino_sensor', name: 'Arduino 感應器', model: 'Arduino Nano', status: 'pending', ip: '77:88:99:AA:BB:CC', isPaired: false }
    ];

    // --- 2. 服務層 (API 對接) ---
    const iotService = {
        /**
         * 獲取裝置列表 (目前從 LocalStorage 讀取，未來可改為 Fetch 請求)
         */
        async fetchDevices() {
            const stored = localStorage.getItem(STORAGE_KEY);
            if (stored) {
                devices = JSON.parse(stored);
            } else {
                devices = defaultDevices;
                this.saveToStorage();
            }
            return devices;
        },

        /**
         * 儲存資料到本地
         */
        saveToStorage() {
            localStorage.setItem(STORAGE_KEY, JSON.stringify(devices));
        },

        /**
         * 連接設備 (API 串接處)
         * TODO: 將此處的 URL 替換為您真實的後端 API
         */
        async connectDevice(deviceId) {
            console.log(`[IoT Service] Attempting to connect to device: ${deviceId}`);
            
            // --- 串接點範例 ---
            /*
            const response = await fetch('/api/connect/', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ device_id: deviceId })
            });
            if (!response.ok) throw new Error('連線失敗');
            */
            
            // 模擬網絡延遲
            return new Promise((resolve) => {
                setTimeout(() => {
                    const device = devices.find(d => d.id === deviceId);
                    if (device) {
                        device.isPaired = true;
                        device.status = 'connected';
                        this.saveToStorage();
                    }
                    resolve({ success: true, device });
                }, 1500);
            });
        },

        /**
         * 更新裝置名稱
         */
        async renameDevice(deviceId, newName) {
            const device = devices.find(d => d.id === deviceId);
            if (device) {
                device.name = newName;
                this.saveToStorage();
                return { success: true };
            }
            return { success: false };
        }
    };

    // --- 3. UI 渲染引擎 ---
    const UIManager = {
        containers: {
            pending: document.getElementById('pending-devices-list'),
            paired: document.getElementById('paired-devices-list'),
            statPaired: document.getElementById('stat-paired-count'),
            statPending: document.getElementById('stat-pending-count'),
            statTotal: document.getElementById('stat-total-count')
        },

        init() {
            this.refreshUI();
        },

        refreshUI() {
            const pendingList = devices.filter(d => !d.isPaired);
            const pairedList = devices.filter(d => d.isPaired);

            // 更新統計數據
            if (this.containers.statPaired) this.containers.statPaired.textContent = pairedList.length;
            if (this.containers.statPending) this.containers.statPending.textContent = pendingList.length;
            if (this.containers.statTotal) this.containers.statTotal.textContent = devices.length;

            // 渲染清單
            this.renderList(this.containers.pending, pendingList, 'pending');
            this.renderList(this.containers.paired, pairedList, 'paired');
        },

        renderList(container, list, type) {
            if (!container) return;
            container.innerHTML = '';
            
            if (list.length === 0) {
                container.innerHTML = `<p style="grid-column: 1/-1; text-align: center; color: var(--text-secondary); padding: 20px;">暫無裝置</p>`;
                return;
            }

            list.forEach(device => {
                const card = this.createDeviceCard(device);
                container.appendChild(card);
            });
        },

        createDeviceCard(device) {
            const div = document.createElement('div');
            div.className = `device-card ${device.isPaired ? 'card-green' : 'card-blue'}`;
            
            // 狀態標籤與顏色
            let statusBadge = '';
            if (device.status === 'connected') {
                statusBadge = `<span class="badge bg-green"><i class="fa-solid fa-wifi"></i> 連接中</span>`;
            } else if (device.status === 'disconnected') {
                statusBadge = `<span class="badge bg-gray"><i class="fa-solid fa-link-slash"></i> 已斷開</span>`;
            } else {
                statusBadge = `<span class="badge bg-blue"><i class="fa-solid fa-link-slash"></i> 待配對</span>`;
            }

            const editBtn = device.isPaired ? `<button class="btn-edit" data-id="${device.id}" title="編輯名稱"><i class="fa-solid fa-pen"></i></button>` : '';

            div.innerHTML = `
                <div class="device-header">
                    <h4 class="device-name">
                        <span class="name-text">${device.name}</span>
                        ${editBtn}
                    </h4>
                    <p>${device.model}</p>
                </div>
                <div class="device-body">
                    <div class="device-row">
                        <span class="label">狀態</span>
                        ${statusBadge}
                    </div>
                    <div class="device-row">
                        <span class="label">IP/MAC位址</span>
                        <span class="value">${device.ip}</span>
                    </div>
                </div>
                ${!device.isPaired ? `<button class="btn-pair bg-blue w-full" data-id="${device.id}">點擊連線</button>` : ''}
            `;

            // 綁定事件
            const pairBtn = div.querySelector('.btn-pair');
            if (pairBtn) {
                pairBtn.addEventListener('click', () => this.handlePairing(pairBtn, device.id));
            }

            const editBtnEl = div.querySelector('.btn-edit');
            if (editBtnEl) {
                editBtnEl.addEventListener('click', () => this.handleRename(device.id));
            }

            return div;
        },

        async handlePairing(button, deviceId) {
            if (button.disabled) return;

            button.disabled = true;
            const originalText = button.innerHTML;
            button.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> 向後端請求連線中...';
            button.style.backgroundColor = '#6b7280';

            try {
                const result = await iotService.connectDevice(deviceId);
                if (result.success) {
                    button.innerHTML = '<i class="fa-solid fa-check"></i> 已成功連線';
                    button.style.backgroundColor = '#10b981';
                    
                    // 短暫延遲後刷新 UI
                    setTimeout(() => {
                        this.refreshUI();
                    }, 1000);
                }
            } catch (error) {
                alert('連線失敗: ' + error.message);
                button.disabled = false;
                button.innerHTML = originalText;
                button.style.backgroundColor = '';
            }
        },

        async handleRename(deviceId) {
            const device = devices.find(d => d.id === deviceId);
            if (!device) return;

            const newName = prompt('請輸入新的裝置名稱：', device.name);
            if (newName && newName.trim() !== '' && newName !== device.name) {
                const result = await iotService.renameDevice(deviceId, newName.trim());
                if (result.success) {
                    this.refreshUI();
                }
            }
        }
    };

    // --- 4. 啟動 ---
    iotService.fetchDevices().then(() => {
        UIManager.init();
    });

});
