export class WebSocketManager {
  constructor(endpoint = '/ws/live') {
    this.endpoint = endpoint;
    this.socket = null;
    this.listeners = new Set();
    this.statusListeners = new Set();
    this.reconnectTimer = null;
    this.isConnecting = false;
    this.status = 'DISCONNECTED'; // 'CONNECTING' | 'CONNECTED' | 'RECONNECTING' | 'DISCONNECTED'
    this.lastMessageAt = null;
  }

  getWsUrl() {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const host = window.location.host || '127.0.0.1:3000';
    return `${protocol}//${host}${this.endpoint}`;
  }

  setStatus(nextStatus) {
    if (this.status !== nextStatus) {
      this.status = nextStatus;
      this.statusListeners.forEach((cb) => cb(nextStatus, this.lastMessageAt));
    }
  }

  connect() {
    if (this.socket && (this.socket.readyState === WebSocket.OPEN || this.socket.readyState === WebSocket.CONNECTING)) {
      return;
    }

    this.isConnecting = true;
    this.setStatus(this.reconnectTimer ? 'RECONNECTING' : 'CONNECTING');
    const url = this.getWsUrl();

    try {
      this.socket = new WebSocket(url);

      this.socket.onopen = () => {
        this.isConnecting = false;
        this.setStatus('CONNECTED');
      };

      this.socket.onmessage = (event) => {
        this.lastMessageAt = Date.now();
        try {
          const data = JSON.parse(event.data);
          this.listeners.forEach((callback) => callback(data));
        } catch (err) {
          console.error(`[WS ${this.endpoint}] Failed to parse JSON frame:`, err);
        }
      };

      this.socket.onclose = () => {
        this.isConnecting = false;
        this.setStatus('RECONNECTING');
        this.scheduleReconnect();
      };

      this.socket.onerror = (err) => {
        console.warn(`[WS ${this.endpoint}] Socket error:`, err);
      };
    } catch (e) {
      this.isConnecting = false;
      this.setStatus('RECONNECTING');
      this.scheduleReconnect();
    }
  }

  scheduleReconnect() {
    if (!this.reconnectTimer && this.listeners.size > 0) {
      this.reconnectTimer = setTimeout(() => {
        this.reconnectTimer = null;
        this.connect();
      }, 3000);
    }
  }

  subscribe(callback) {
    this.listeners.add(callback);
    if (!this.socket || this.socket.readyState === WebSocket.CLOSED) {
      this.connect();
    }
    return () => {
      this.listeners.delete(callback);
    };
  }

  subscribeStatus(callback) {
    this.statusListeners.add(callback);
    callback(this.status, this.lastMessageAt);
    return () => {
      this.statusListeners.delete(callback);
    };
  }

  disconnect() {
    if (this.reconnectTimer) {
      clearTimeout(this.reconnectTimer);
      this.reconnectTimer = null;
    }
    if (this.socket) {
      this.socket.close();
      this.socket = null;
    }
    this.setStatus('DISCONNECTED');
  }
}

export const wsSignals = new WebSocketManager('/ws/signals');
export const wsLogs = new WebSocketManager('/ws/logs');
export const wsHeartbeat = new WebSocketManager('/ws/heartbeat');
export const wsVehicles = new WebSocketManager('/ws/vehicles');
export const wsManager = new WebSocketManager('/ws/live');
