/**
 * devices.js - 裝置管理核心邏輯
 * 已對接後端 API: /devices/, /devices/broadcast/, ws://.../pairing/
 */

document.addEventListener('DOMContentLoaded', () => {
    
    let pairedDevices = [];
    let pendingDevices = []; // 由 WebSocket 搜尋到的裝置
    let pairingSocket = null;
    let isSearching = false;

    // --- 1. 服務層 (API 對接) ---
    const iotService = {
        /**
         * 獲取已配對裝置列表
         */
        async fetchPairedDevices() {
            try {
                const data = await window.apiFetch('/devices/');
                pairedDevices = data.results || data || [];
                return pairedDevices;
            } catch (e) {
                console.warn("獲取裝置列表失敗，使用模擬數據", e);
                pairedDevices = [{
                    id: "ESP32-9A4B",
                    device_name: "工作桌 ESP32 番茄鐘",
                    device_type: "ESP32 Pomodoro",
                    is_online: true,
                    is_active: true
                }];
                return pairedDevices;
            }
        },

        /**
         * 獲取廣播搜尋狀態
         */
        async fetchBroadcastStatus() {
            try {
                const data = await window.apiFetch('/devices/broadcast/');
                return Boolean(data.is_broadcasting);
            } catch (e) {
                return false;
            }
        },

        /**
         * 切換廣播搜尋
         */
        async toggleBroadcast(start = true) {
            try {
                const action = start ? 'start' : 'stop';
                await window.apiFetch('/devices/broadcast/', {
                    method: 'POST',
                    body: JSON.stringify({ action })
                });
                return true;
            } catch (e) {
                alert("切換搜尋狀態失敗: " + e.message);
                return false;
            }
        },

        /**
         * 配對/註冊新設備
         */
        async registerDevice(deviceData) {
            // deviceData 包含 { id (chip_id), device_name, device_type }
            try {
                const result = await window.apiFetch('/devices/', {
                    method: 'POST',
                    body: JSON.stringify({
                        id: deviceData.chip_id,
                        device_name: deviceData.device_name,
                        device_type: deviceData.device_type,
                        is_active: true
                    })
                });
                return { success: true, data: result };
            } catch (e) {
                throw e;
            }
        },

        /**
         * 更新裝置名稱
         */
        async renameDevice(deviceId, newName) {
            try {
                await window.apiFetch(`/devices/${deviceId}/`, {
                    method: 'PATCH',
                    body: JSON.stringify({ device_name: newName })
                });
                return { success: true };
            } catch (e) {
                alert("更新名稱失敗: " + e.message);
                return { success: false };
            }
        },

        /**
         * 刪除裝置
         */
        async deleteDevice(deviceId) {
            if (!confirm('確定要刪除此裝置嗎？')) return { success: false };
            try {
                await window.apiFetch(`/devices/${deviceId}/`, {
                    method: 'DELETE'
                });
                return { success: true };
            } catch (e) {
                alert("刪除失敗: " + e.message);
                return { success: false };
            }
        }
    };

    // --- 2. WebSocket 處理 ---
    function initPairingSocket() {
        if (pairingSocket) return;

        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        const host = window.location.host || 'localhost:8080';
        const wsUrl = `${protocol}//${host}/devices/ws/pairing/`;

        pairingSocket = new WebSocket(wsUrl);

        pairingSocket.onmessage = (event) => {
            try {
                const device = JSON.parse(event.data);
                if (device.chip_id) {
                    // 檢查是否已在 pending 或 paired 列表中
                    const existsPaired = pairedDevices.some(d => d.id === device.chip_id);
                    const existsPending = pendingDevices.some(d => d.chip_id === device.chip_id);
                    
                    if (!existsPaired && !existsPending) {
                        pendingDevices.push(device);
                        UIManager.refreshUI();
                    }
                }
            } catch (e) {
                console.error("WS 訊息解析錯誤", e);
            }
        };

        pairingSocket.onclose = () => {
            pairingSocket = null;
            if (isSearching) {
                console.warn("WebSocket 已中斷，嘗試重新連線...");
                setTimeout(initPairingSocket, 3000);
            }
        };

        pairingSocket.onerror = (e) => {
            console.error("WebSocket 錯誤", e);
        };
    }

    function closePairingSocket() {
        if (pairingSocket) {
            pairingSocket.close();
            pairingSocket = null;
        }
    }

    // --- 3. UI 渲染引擎 ---
    const UIManager = {
        containers: {
            pending: document.getElementById('pending-devices-list'),
            paired: document.getElementById('paired-devices-list'),
            statPaired: document.getElementById('stat-paired-count'),
            statPending: document.getElementById('stat-pending-count'),
            statTotal: document.getElementById('stat-total-count'),
            searchBtn: document.getElementById('search-toggle-btn')
        },

        async init() {
            await iotService.fetchPairedDevices();
            isSearching = await iotService.fetchBroadcastStatus();
            
            if (isSearching) {
                initPairingSocket();
                this.updateSearchBtnUI(true);
            }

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

        async handleToggleSearch() {
            const nextState = !isSearching;
            const success = await iotService.toggleBroadcast(nextState);
            if (success) {
                isSearching = nextState;
                this.updateSearchBtnUI(isSearching);
                if (isSearching) {
                    pendingDevices = []; // 清空舊的搜尋結果
                    initPairingSocket();
                } else {
                    closePairingSocket();
                }
                this.refreshUI();
            }
        },

        refreshUI() {
            // 更新統計數據
            const pairedCount = pairedDevices.length;
            const pendingCount = pendingDevices.length;
            
            if (this.containers.statPaired) this.containers.statPaired.textContent = pairedCount;
            if (this.containers.statPending) this.containers.statPending.textContent = pendingCount;
            if (this.containers.statTotal) this.containers.statTotal.textContent = pairedCount + pendingCount;

            // 渲染清單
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
            
            const isOnline = device.is_online ?? device.is_active;
            const statusBadge = isOnline 
                ? `<span class="badge bg-green"><i class="fa-solid fa-wifi"></i> 運作中</span>`
                : `<span class="badge bg-gray"><i class="fa-solid fa-link-slash"></i> 離線</span>`;

            div.innerHTML = `
                <div class="device-header">
                    <h4 class="device-name">
                        <span class="name-text">${device.device_name}</span>
                        <div class="flex gap-2">
                             <button class="btn-edit" data-id="${device.id}" title="編輯名稱"><i class="fa-solid fa-pen"></i></button>
                             <button class="btn-delete text-red-500" data-id="${device.id}" title="刪除裝置"><i class="fa-solid fa-trash"></i></button>
                        </div>
                    </h4>
                    <p>${device.device_type} (ID: ${device.id})</p>
                </div>
                <div class="device-body">
                    <div class="device-row">
                        <span class="label">狀態</span>
                        ${statusBadge}
                    </div>
                </div>
            `;

            div.querySelector('.btn-edit').addEventListener('click', () => this.handleRename(device.id));
            div.querySelector('.btn-delete').addEventListener('click', () => this.handleDelete(device.id));

            return div;
        },

        createPendingCard(device) {
            const div = document.createElement('div');
            div.className = `device-card card-blue`;
            
            div.innerHTML = `
                <div class="device-header">
                    <h4 class="device-name">${device.device_name || '未命名裝置'}</h4>
                    <p>${device.device_type} (Chip ID: ${device.chip_id})</p>
                </div>
                <div class="device-body">
                    <div class="device-row">
                        <span class="label">IP 位址</span>
                        <span class="value">${device.ip}</span>
                    </div>
                </div>
                <button class="btn-pair bg-blue w-full mt-4" data-id="${device.chip_id}">配對並新增</button>
            `;

            div.querySelector('.btn-pair').addEventListener('click', (e) => this.handlePairing(e.target, device));

            return div;
        },

        async handlePairing(button, deviceData) {
            if (button.disabled) return;

            button.disabled = true;
            const originalText = button.innerHTML;
            button.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> 配對中...';

            try {
                const result = await iotService.registerDevice(deviceData);
                if (result.success) {
                    button.innerHTML = '<i class="fa-solid fa-check"></i> 配對成功';
                    button.classList.replace('bg-blue', 'bg-green');
                    
                    // 從待配對移除，加入已配對
                    pendingDevices = pendingDevices.filter(d => d.chip_id !== deviceData.chip_id);
                    await iotService.fetchPairedDevices();
                    
                    setTimeout(() => {
                        this.refreshUI();
                    }, 1000);
                    
                    if (result.data && result.data.key) {
                        alert(`配對成功！\n裝置 API Key: ${result.data.key}\n(請妥善紀錄，此金鑰只會顯示這一次)`);
                    }
                }
            } catch (error) {
                alert('配對失敗: ' + error.message);
                button.disabled = false;
                button.innerHTML = originalText;
            }
        },

        async handleRename(deviceId) {
            const device = pairedDevices.find(d => d.id === deviceId);
            if (!device) return;

            const newName = prompt('請輸入新的裝置名稱：', device.device_name);
            if (newName && newName.trim() !== '' && newName !== device.device_name) {
                const result = await iotService.renameDevice(deviceId, newName.trim());
                if (result.success) {
                    await iotService.fetchPairedDevices();
                    this.refreshUI();
                }
            }
        },

        async handleDelete(deviceId) {
            const result = await iotService.deleteDevice(deviceId);
            if (result.success) {
                await iotService.fetchPairedDevices();
                this.refreshUI();
            }
        }
    };

    // --- 4. 啟動 ---
    UIManager.init();

});
