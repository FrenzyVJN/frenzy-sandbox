// VM Types and Interfaces
export interface VM {
  id: string;
  vnc_port: number;
  disk_image: string;
  process_pid: number | null;
  status: 'creating' | 'running' | 'stopped';
  guacamole_url?: string;
}

export interface CreateVMResponse {
  id: string;
  vnc_port: number;
  status: string;
  guacamole_url?: string;
  access_info: {
    vnc_direct: string;
    guacamole_web?: string;
    note: string;
  };
}

export interface VMOperationResponse {
  message: string;
  status?: string;
}

export interface APIError {
  error?: string;
  detail?: string;
}

// VM Service Class
export class VMService {
  private baseURL: string;

  constructor(baseURL = '') {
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
        const errorData: APIError = await response.json();
        throw new Error(errorData.error || errorData.detail || `HTTP ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error(`API request failed for ${endpoint}:`, error);
      throw error;
    }
  }

  // Health check
  async healthCheck() {
    return this.request<{ status: string }>('/api/health');
  }

  // VM Operations
  async createVM(): Promise<CreateVMResponse> {
    return this.request<CreateVMResponse>('/api/vms', {
      method: 'POST',
    });
  }

  async listVMs(): Promise<VM[]> {
    return this.request<VM[]>('/api/vms');
  }

  async getVM(vmId: string): Promise<VM> {
    return this.request<VM>(`/api/vms/${vmId}`);
  }

  async stopVM(vmId: string): Promise<VMOperationResponse> {
    return this.request<VMOperationResponse>(`/api/vms/${vmId}/stop`, {
      method: 'POST',
    });
  }

  async startVM(vmId: string): Promise<VMOperationResponse> {
    return this.request<VMOperationResponse>(`/api/vms/${vmId}/start`, {
      method: 'POST',
    });
  }

  async deleteVM(vmId: string): Promise<VMOperationResponse> {
    return this.request<VMOperationResponse>(`/api/vms/${vmId}`, {
      method: 'DELETE',
    });
  }

  // Utility methods
  openVMInGuacamole(vm: VM | CreateVMResponse) {
    if ('guacamole_url' in vm && vm.guacamole_url) {
      window.open(vm.guacamole_url, '_blank');
    }
  }

  getDirectVNCURL(vm: VM | CreateVMResponse): string {
    return `vnc://localhost:${vm.vnc_port}`;
  }
}

// Create singleton instance
export const vmService = new VMService();