// Network Lab Service for Task 2 Integration

export interface NetworkInterface {
  name: string;
  ip: string;
  subnet: string;
  network: string;
}

export interface NetworkDevice {
  id: string;
  name: string;
  type: 'router' | 'pc';
  vnc_port: number;
  status: 'running' | 'stopped' | 'starting';
  process_pid?: number;
  interfaces: NetworkInterface[];
  guacamole_url?: string;
}

export interface NetworkLab {
  id: string;
  name: string;
  description: string;
  status: 'running' | 'stopped' | 'starting';
  devices: NetworkDevice[];
  networks: string[];
  created_at?: string;
  device_count?: number;
}

export interface CreateLabResponse {
  id: string;
  name: string;
  description: string;
  status: string;
  devices: NetworkDevice[];
  networks: string[];
  access_info: {
    note: string;
    config_endpoint: string;
  };
}

class NetworkLabService {
  private baseURL: string;

  constructor(baseURL = 'http://localhost:8000') {
    this.baseURL = baseURL;
  }

  private async request<T>(endpoint: string, options: RequestInit = {}): Promise<T> {
    try {
      const response = await fetch(`${this.baseURL}${endpoint}`, {
        headers: {
          'Content-Type': 'application/json',
          ...options.headers,
        },
        ...options,
      });

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.detail || `HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('Network Lab API request failed:', error);
      throw error;
    }
  }

  // Lab Operations
  async createTask2Lab(): Promise<CreateLabResponse> {
    return this.request<CreateLabResponse>('/api/labs/task2', { method: 'POST' });
  }

  async listLabs(): Promise<NetworkLab[]> {
    return this.request<NetworkLab[]>('/api/labs');
  }

  async getLabDetails(labId: string): Promise<NetworkLab> {
    return this.request<NetworkLab>(`/api/labs/${labId}`);
  }

  async startLab(labId: string): Promise<{ message: string; status: string; devices: NetworkDevice[] }> {
    return this.request(`/api/labs/${labId}/start`, { method: 'POST' });
  }

  async stopLab(labId: string): Promise<{ message: string; status: string }> {
    return this.request(`/api/labs/${labId}/stop`, { method: 'POST' });
  }

  async deleteLab(labId: string): Promise<{ message: string }> {
    return this.request(`/api/labs/${labId}`, { method: 'DELETE' });
  }

  async getLabConfig(labId: string): Promise<string> {
    const response = await fetch(`${this.baseURL}/api/labs/${labId}/config`);
    if (!response.ok) {
      throw new Error(`Failed to get lab config: ${response.status}`);
    }
    return await response.text();
  }

  // Utility methods
  openDeviceVNC(device: NetworkDevice) {
    const vncUrl = `vnc://localhost:${device.vnc_port}`;
    // Try to open with system VNC client
    window.open(vncUrl, '_blank');
  }

  openDeviceGuacamole(device: NetworkDevice) {
    // Open Guacamole web interface if available
    if (device.guacamole_url) {
      window.open(device.guacamole_url, '_blank');
    } else {
      // Fallback to main Guacamole interface
      window.open('http://localhost:8080/guacamole', '_blank');
    }
  }

  getDeviceVNCUrl(device: NetworkDevice): string {
    return `vnc://localhost:${device.vnc_port}`;
  }

  downloadLabConfig(lab: NetworkLab, config: string) {
    const blob = new Blob([config], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${lab.name.replace(/\s+/g, '_')}_config.txt`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  }

  // Network topology helpers
  getNetworkTopology(lab: NetworkLab) {
    const topology = {
      router: lab.devices.find(d => d.type === 'router'),
      pcs: lab.devices.filter(d => d.type === 'pc'),
      networks: lab.networks
    };
    return topology;
  }

  // Connectivity test helpers
  getConnectivityTests(lab: NetworkLab) {
    const router = lab.devices.find(d => d.type === 'router');
    const pcs = lab.devices.filter(d => d.type === 'pc');
    
    if (!router || pcs.length < 2) return [];

    const tests = [];
    
    // PC to router tests
    pcs.forEach(pc => {
      const pcInterface = pc.interfaces[0];
      const routerInterface = router.interfaces.find(ri => 
        ri.network === pcInterface.network
      );
      
      if (routerInterface) {
        tests.push({
          from: `${pc.name} (${pcInterface.ip})`,
          to: `Router ${routerInterface.name} (${routerInterface.ip})`,
          command: `ping ${routerInterface.ip}`,
          description: 'Test connectivity to local gateway'
        });
      }
    });

    // PC to PC tests (cross-subnet)
    if (pcs.length >= 2) {
      const pc1 = pcs[0];
      const pc2 = pcs[1];
      
      tests.push({
        from: `${pc1.name} (${pc1.interfaces[0].ip})`,
        to: `${pc2.name} (${pc2.interfaces[0].ip})`,
        command: `ping ${pc2.interfaces[0].ip}`,
        description: 'Test inter-subnet routing'
      });

      tests.push({
        from: `${pc2.name} (${pc2.interfaces[0].ip})`,
        to: `${pc1.name} (${pc1.interfaces[0].ip})`,
        command: `ping ${pc1.interfaces[0].ip}`,
        description: 'Test inter-subnet routing (reverse)'
      });
    }

    return tests;
  }
}

// Export singleton instance
export const networkLabService = new NetworkLabService();
export default networkLabService;