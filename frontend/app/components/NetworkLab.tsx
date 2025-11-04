'use client';

import React, { useState, useEffect } from 'react';
import { 
  Network, 
  Router, 
  Monitor, 
  Play, 
  Square, 
  Trash2, 
  Download,
  ExternalLink,
  Wifi,
  Server,
  Activity,
  Clock,
  CheckCircle,
  AlertCircle
} from 'lucide-react';
import { networkLabService, NetworkLab, NetworkDevice, CreateLabResponse } from '../lib/network-lab-service';

interface NetworkLabProps {
  onClose?: () => void;
}

export const NetworkLabComponent: React.FC<NetworkLabProps> = ({ onClose }) => {
  const [labs, setLabs] = useState<NetworkLab[]>([]);
  const [selectedLab, setSelectedLab] = useState<NetworkLab | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string>('');
  const [labConfig, setLabConfig] = useState<string>('');

  useEffect(() => {
    loadLabs();
  }, []);

  const loadLabs = async () => {
    try {
      setError('');
      const labsData = await networkLabService.listLabs();
      setLabs(labsData);
    } catch (error) {
      setError('Failed to load network labs');
      console.error('Failed to load labs:', error);
    }
  };

  const createTask2Lab = async () => {
    setLoading(true);
    setError('');
    
    try {
      const newLab: CreateLabResponse = await networkLabService.createTask2Lab();
      await loadLabs();
      
      // Auto-select the new lab
      const labDetails = await networkLabService.getLabDetails(newLab.id);
      setSelectedLab(labDetails);
      
    } catch (error) {
      setError(`Failed to create lab: ${error instanceof Error ? error.message : 'Unknown error'}`);
    } finally {
      setLoading(false);
    }
  };

  const startLab = async (labId: string) => {
    setLoading(true);
    try {
      setError('');
      await networkLabService.startLab(labId);
      await loadLabs();
      
      if (selectedLab?.id === labId) {
        const updatedLab = await networkLabService.getLabDetails(labId);
        setSelectedLab(updatedLab);
      }
    } catch (error) {
      setError(`Failed to start lab: ${error instanceof Error ? error.message : 'Unknown error'}`);
    } finally {
      setLoading(false);
    }
  };

  const stopLab = async (labId: string) => {
    setLoading(true);
    try {
      setError('');
      await networkLabService.stopLab(labId);
      await loadLabs();
      
      if (selectedLab?.id === labId) {
        const updatedLab = await networkLabService.getLabDetails(labId);
        setSelectedLab(updatedLab);
      }
    } catch (error) {
      setError(`Failed to stop lab: ${error instanceof Error ? error.message : 'Unknown error'}`);
    } finally {
      setLoading(false);
    }
  };

  const deleteLab = async (labId: string) => {
    if (!confirm('Are you sure you want to delete this lab? This will remove all devices and configurations.')) {
      return;
    }
    
    setLoading(true);
    try {
      setError('');
      await networkLabService.deleteLab(labId);
      await loadLabs();
      
      if (selectedLab?.id === labId) {
        setSelectedLab(null);
      }
    } catch (error) {
      setError(`Failed to delete lab: ${error instanceof Error ? error.message : 'Unknown error'}`);
    } finally {
      setLoading(false);
    }
  };

  const loadLabConfig = async (labId: string) => {
    try {
      const config = await networkLabService.getLabConfig(labId);
      setLabConfig(config);
    } catch (error) {
      setError(`Failed to load lab config: ${error instanceof Error ? error.message : 'Unknown error'}`);
    }
  };

  const downloadConfig = () => {
    if (selectedLab && labConfig) {
      networkLabService.downloadLabConfig(selectedLab, labConfig);
    }
  };

  const openDeviceVNC = (device: NetworkDevice) => {
    networkLabService.openDeviceVNC(device);
  };

  const selectLab = async (lab: NetworkLab) => {
    try {
      const labDetails = await networkLabService.getLabDetails(lab.id);
      setSelectedLab(labDetails);
      await loadLabConfig(lab.id);
    } catch (error) {
      setError(`Failed to load lab details: ${error instanceof Error ? error.message : 'Unknown error'}`);
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'running':
        return <CheckCircle className="w-4 h-4 text-green-400" />;
      case 'starting':
        return <Activity className="w-4 h-4 text-yellow-400 animate-pulse" />;
      case 'stopped':
        return <AlertCircle className="w-4 h-4 text-gray-400" />;
      default:
        return <Clock className="w-4 h-4 text-gray-400" />;
    }
  };

  const getDeviceIcon = (type: string) => {
    switch (type) {
      case 'router':
        return <Router className="w-5 h-5 text-blue-400" />;
      case 'pc':
        return <Monitor className="w-5 h-5 text-green-400" />;
      default:
        return <Server className="w-5 h-5 text-gray-400" />;
    }
  };

  return (
    <div className="fixed inset-0 bg-black/50 backdrop-blur-sm z-50 flex items-center justify-center p-4">
      <div className="bg-gray-800 rounded-xl border border-gray-700 shadow-2xl max-w-6xl w-full max-h-[90vh] overflow-hidden">
        {/* Header */}
        <div className="flex items-center justify-between p-6 border-b border-gray-700">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center">
              <Network className="w-4 h-4 text-white" />
            </div>
            <div>
              <h2 className="text-xl font-bold text-white">Network Labs</h2>
              <p className="text-gray-400 text-sm">Task 2: Basic Routed Network</p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="text-gray-400 hover:text-white transition-colors"
          >
            ✕
          </button>
        </div>

        <div className="flex h-[calc(90vh-120px)]">
          {/* Lab List Sidebar */}
          <div className="w-80 border-r border-gray-700 flex flex-col">
            <div className="p-4 border-b border-gray-700">
              <button
                onClick={createTask2Lab}
                disabled={loading}
                className="w-full bg-gradient-to-r from-blue-500 to-purple-600 text-white px-4 py-2 rounded-lg hover:from-blue-600 hover:to-purple-700 transition-all disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
              >
                <Network className="w-4 h-4" />
                {loading ? 'Creating...' : 'Create Task 2 Lab'}
              </button>
            </div>

            <div className="flex-1 overflow-y-auto p-4 space-y-3">
              {labs.map((lab) => (
                <div
                  key={lab.id}
                  onClick={() => selectLab(lab)}
                  className={`p-4 rounded-lg border cursor-pointer transition-all ${
                    selectedLab?.id === lab.id
                      ? 'border-blue-500 bg-blue-500/10'
                      : 'border-gray-600 hover:border-gray-500 bg-gray-700/50'
                  }`}
                >
                  <div className="flex items-center justify-between mb-2">
                    <h3 className="font-medium text-white truncate">{lab.name}</h3>
                    {getStatusIcon(lab.status)}
                  </div>
                  <p className="text-gray-400 text-sm mb-2 line-clamp-2">{lab.description}</p>
                  <div className="flex items-center justify-between text-xs text-gray-500">
                    <span>{lab.device_count || lab.devices?.length || 0} devices</span>
                    <span>{lab.networks?.length || 0} networks</span>
                  </div>
                </div>
              ))}

              {labs.length === 0 && !loading && (
                <div className="text-center py-8 text-gray-400">
                  <Network className="w-12 h-12 mx-auto mb-3 opacity-50" />
                  <p>No network labs created yet</p>
                  <p className="text-sm">Create your first Task 2 lab above</p>
                </div>
              )}
            </div>
          </div>

          {/* Lab Details */}
          <div className="flex-1 flex flex-col">
            {selectedLab ? (
              <>
                {/* Lab Header */}
                <div className="p-6 border-b border-gray-700">
                  <div className="flex items-center justify-between mb-4">
                    <div>
                      <h3 className="text-lg font-bold text-white">{selectedLab.name}</h3>
                      <p className="text-gray-400">{selectedLab.description}</p>
                    </div>
                    <div className="flex items-center gap-2">
                      {getStatusIcon(selectedLab.status)}
                      <span className="text-sm text-gray-300 capitalize">{selectedLab.status}</span>
                    </div>
                  </div>

                  {/* Lab Controls */}
                  <div className="flex items-center gap-3">
                    <button
                      onClick={() => startLab(selectedLab.id)}
                      disabled={loading || selectedLab.status === 'running'}
                      className="bg-green-600 hover:bg-green-700 text-white px-4 py-2 rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
                    >
                      <Play className="w-4 h-4" />
                      Start Lab
                    </button>
                    <button
                      onClick={() => stopLab(selectedLab.id)}
                      disabled={loading || selectedLab.status === 'stopped'}
                      className="bg-yellow-600 hover:bg-yellow-700 text-white px-4 py-2 rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
                    >
                      <Square className="w-4 h-4" />
                      Stop Lab
                    </button>
                    <button
                      onClick={downloadConfig}
                      disabled={!labConfig}
                      className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
                    >
                      <Download className="w-4 h-4" />
                      Config
                    </button>
                    <button
                      onClick={() => deleteLab(selectedLab.id)}
                      disabled={loading}
                      className="bg-red-600 hover:bg-red-700 text-white px-4 py-2 rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
                    >
                      <Trash2 className="w-4 h-4" />
                      Delete
                    </button>
                  </div>
                </div>

                {/* Devices Grid */}
                <div className="flex-1 overflow-y-auto p-6">
                  <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 mb-6">
                    {selectedLab.devices.map((device) => (
                      <div
                        key={device.id}
                        className="bg-gray-700/50 rounded-lg border border-gray-600 p-4"
                      >
                        <div className="flex items-center justify-between mb-3">
                          <div className="flex items-center gap-2">
                            {getDeviceIcon(device.type)}
                            <h4 className="font-medium text-white">{device.name}</h4>
                          </div>
                          {getStatusIcon(device.status)}
                        </div>

                        <div className="space-y-2 mb-4">
                          {device.interfaces.map((iface, idx) => (
                            <div key={idx} className="text-sm">
                              <div className="flex items-center gap-2 text-gray-300">
                                <Wifi className="w-3 h-3" />
                                <span className="font-medium">{iface.name}</span>
                              </div>
                              <div className="ml-5 text-gray-400">
                                <div>{iface.ip}/{iface.subnet}</div>
                                <div className="text-xs">{iface.network}</div>
                              </div>
                            </div>
                          ))}
                        </div>

                        <div className="flex items-center justify-between text-xs text-gray-500 mb-3">
                          <span>VNC Port: {device.vnc_port}</span>
                          {device.process_pid && <span>PID: {device.process_pid}</span>}
                        </div>

                        <div className="flex gap-2">
                          <button
                            onClick={() => openDeviceVNC(device)}
                            disabled={device.status !== 'running'}
                            className="flex-1 bg-blue-600 hover:bg-blue-700 text-white px-3 py-2 rounded text-sm transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
                          >
                            <ExternalLink className="w-3 h-3" />
                            VNC
                          </button>
                          <button
                            onClick={() => networkLabService.openDeviceGuacamole(device)}
                            disabled={device.status !== 'running'}
                            className="flex-1 bg-green-600 hover:bg-green-700 text-white px-3 py-2 rounded text-sm transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
                          >
                            <Monitor className="w-3 h-3" />
                            Web
                          </button>
                        </div>
                      </div>
                    ))}
                  </div>

                  {/* Network Topology */}
                  <div className="bg-gray-700/30 rounded-lg border border-gray-600 p-4">
                    <h4 className="font-medium text-white mb-3 flex items-center gap-2">
                      <Network className="w-4 h-4" />
                      Network Topology
                    </h4>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
                      {selectedLab.networks.map((network, idx) => (
                        <div key={idx} className="bg-gray-800/50 rounded p-3">
                          <div className="font-medium text-blue-400 mb-1">{network}</div>
                          <div className="text-gray-400 text-xs">
                            Connected devices: {
                              selectedLab.devices.filter(d => 
                                d.interfaces.some(i => i.network === network)
                              ).map(d => d.name).join(', ')
                            }
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              </>
            ) : (
              <div className="flex-1 flex items-center justify-center text-gray-400">
                <div className="text-center">
                  <Network className="w-16 h-16 mx-auto mb-4 opacity-50" />
                  <p className="text-lg mb-2">Select a Network Lab</p>
                  <p className="text-sm">Choose a lab from the sidebar to view details and manage devices</p>
                </div>
              </div>
            )}
          </div>
        </div>

        {/* Error Display */}
        {error && (
          <div className="p-4 bg-red-500/20 border-t border-red-500/50">
            <p className="text-red-300 text-sm">{error}</p>
          </div>
        )}
      </div>
    </div>
  );
};