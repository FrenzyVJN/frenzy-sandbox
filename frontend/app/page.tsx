'use client';

import React, { useState, useEffect, useCallback } from 'react';
import {
  ReactFlow,
  Controls,
  Background,
  useNodesState,
  useEdgesState,
  addEdge,
  Connection,
  Edge,
  BackgroundVariant,
  Panel,
} from '@xyflow/react';

import { vmService, VM, CreateVMResponse } from './lib/vm-service';
import { VMNode } from './components/VMNode';
import { GenericNode } from './components/GenericNode';
import { NodePalette } from './components/NodePalette';
import { PropertiesPanel } from './components/PropertiesPanel';
import { Toolbar } from './components/Toolbar';
import { NetworkLabComponent } from './components/NetworkLab';
import { 
  nodeTypes, 
  nodeTemplates, 
  type CustomNode, 
  type CustomEdge, 
  type NodeTemplate 
} from './components/node-types';
import { 
  Settings, 
  Save, 
  Upload, 
  Download, 
  Trash2, 
  ZoomIn, 
  ZoomOut,
  RotateCcw,
  Network
} from 'lucide-react';

const nodeTypeComponents = {
  [nodeTypes.VM_NODE]: (props: any) => <VMNode {...props} />,
  [nodeTypes.NETWORK_NODE]: (props: any) => <GenericNode {...props} type="network" />,
  [nodeTypes.STORAGE_NODE]: (props: any) => <GenericNode {...props} type="storage" />,
  [nodeTypes.INPUT_NODE]: (props: any) => <GenericNode {...props} type="input" />,
  [nodeTypes.OUTPUT_NODE]: (props: any) => <GenericNode {...props} type="output" />,
};

export default function LabEnvironment() {
  const [nodes, setNodes, onNodesChange] = useNodesState<CustomNode>([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState<CustomEdge>([]);
  const [vms, setVMs] = useState<VM[]>([]);
  const [isConnected, setIsConnected] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string>('');
  const [selectedNode, setSelectedNode] = useState<CustomNode | null>(null);
  const [showNetworkLab, setShowNetworkLab] = useState(false);

  useEffect(() => {
    checkConnection();
    loadVMs();
    
    // Start with empty canvas for now
    // Commented out demo nodes - user can add VMs as needed
    // const initialNodes: CustomNode[] = [
    //   {
    //     id: 'demo-vm-1',
    //     type: nodeTypes.VM_NODE,
    //     position: { x: 250, y: 150 },
    //     data: {
    //       label: 'Development VM',
    //       status: 'stopped',
    //       properties: {
    //         memory: '4GB',
    //         cpu: '2 cores',
    //         disk: '40GB'
    //       }
    //     }
    //   }
    // ];
    // 
    // setNodes(initialNodes);
  }, []);

  // Update VM nodes when VMs change
  useEffect(() => {
    setNodes((currentNodes) => 
      currentNodes.map((node) => {
        if (node.type === nodeTypes.VM_NODE && node.data.vmId) {
          const vm = vms.find(v => v.id === node.data.vmId);
          if (vm) {
            return {
              ...node,
              data: {
                ...node.data,
                status: vm.status as any,
                vncPort: vm.vnc_port,
                pid: vm.process_pid
              }
            };
          }
        }
        return node;
      })
    );
  }, [vms, setNodes]);

  const checkConnection = async () => {
    try {
      await vmService.healthCheck();
      setIsConnected(true);
    } catch (error) {
      setIsConnected(false);
      console.error('VM service connection failed:', error);
    }
  };

  const loadVMs = async () => {
    try {
      setError('');
      const vmsData = await vmService.listVMs();
      setVMs(vmsData);
    } catch (error) {
      setError('Failed to load VMs');
      console.error('Failed to load VMs:', error);
    }
  };

  const onConnect = useCallback(
    (params: Connection) => setEdges((eds) => addEdge(params, eds)),
    [setEdges]
  );

  const onNodeAdd = useCallback((template: NodeTemplate) => {
    const newNode: CustomNode = {
      id: `${template.type}-${Date.now()}`,
      type: template.type,
      position: { 
        x: Math.random() * 400 + 100, 
        y: Math.random() * 300 + 100 
      },
      data: { ...template.defaultData }
    };

    setNodes((nds) => [...nds, newNode]);
  }, [setNodes]);

  const createVMFromNode = async (nodeId: string) => {
    console.log('createVMFromNode called with nodeId:', nodeId);
    setLoading(true);
    setError('');
    
    try {
      console.log('Calling vmService.createVM()...');
      const newVM: CreateVMResponse = await vmService.createVM();
      console.log('VM created successfully:', newVM);
      await loadVMs();
      
      // Update the node with the VM data
      setNodes((currentNodes) =>
        currentNodes.map((node) =>
          node.id === nodeId
            ? {
                ...node,
                data: {
                  ...node.data,
                  vmId: newVM.id,
                  status: 'starting' as any,
                  vncPort: newVM.vnc_port,
                  label: `VM ${newVM.id.slice(0, 8)}`
                }
              }
            : node
        )
      );
      
      if (newVM.guacamole_url) {
        setTimeout(() => {
          vmService.openVMInGuacamole(newVM);
        }, 1000);
      }
    } catch (error) {
      setError(`Failed to create VM: ${error instanceof Error ? error.message : 'Unknown error'}`);
    } finally {
      setLoading(false);
    }
  };

  const startVM = async (vmId: string) => {
    try {
      setError('');
      const result = await vmService.startVM(vmId);
      await loadVMs();
      
      if (result && typeof result === 'object' && 'guacamole_url' in result && typeof result.guacamole_url === 'string') {
        setTimeout(() => {
          window.open(result.guacamole_url as string, '_blank');
        }, 1000);
      }
    } catch (error) {
      setError(`Failed to start VM: ${error instanceof Error ? error.message : 'Unknown error'}`);
    }
  };

  const stopVM = async (vmId: string) => {
    try {
      setError('');
      await vmService.stopVM(vmId);
      await loadVMs();
    } catch (error) {
      setError(`Failed to stop VM: ${error instanceof Error ? error.message : 'Unknown error'}`);
    }
  };

  const deleteVM = async (vmId: string) => {
    try {
      setError('');
      await vmService.deleteVM(vmId);
      await loadVMs();
      
      // Remove VM reference from node
      setNodes((currentNodes) =>
        currentNodes.map((node) =>
          node.data.vmId === vmId
            ? {
                ...node,
                data: {
                  ...node.data,
                  vmId: undefined,
                  status: undefined,
                  vncPort: undefined,
                  pid: undefined,
                  label: 'VM Node'
                }
              }
            : node
        )
      );
    } catch (error) {
      setError(`Failed to delete VM: ${error instanceof Error ? error.message : 'Unknown error'}`);
    }
  };

  const accessVM = (vmId: string) => {
    const vm = vms.find(v => v.id === vmId);
    if (vm) {
      vmService.openVMInGuacamole(vm);
    }
  };

  const clearCanvas = () => {
    setNodes([]);
    setEdges([]);
  };

  const onNodeClick = (event: React.MouseEvent, node: CustomNode) => {
    setSelectedNode(node);
  };

  const updateNodeData = useCallback((nodeId: string, newData: Partial<CustomNode['data']>) => {
    setNodes((currentNodes) =>
      currentNodes.map((node) =>
        node.id === nodeId
          ? { ...node, data: { ...node.data, ...newData } }
          : node
      )
    );
  }, [setNodes]);

  const deleteNode = useCallback((nodeId: string) => {
    setNodes((currentNodes) => currentNodes.filter((node) => node.id !== nodeId));
    setEdges((currentEdges) => currentEdges.filter((edge) => 
      edge.source !== nodeId && edge.target !== nodeId
    ));
    if (selectedNode?.id === nodeId) {
      setSelectedNode(null);
    }
  }, [setNodes, setEdges, selectedNode]);

  const handleKeyDown = useCallback((event: KeyboardEvent) => {
    if (event.key === 'Delete' && selectedNode) {
      // If it's a VM node with an active VM, ask for confirmation
      if (selectedNode.type === nodeTypes.VM_NODE && selectedNode.data.vmId) {
        if (confirm(`Delete node "${selectedNode.data.label}" and its associated VM?`)) {
          if (selectedNode.data.vmId) {
            deleteVM(selectedNode.data.vmId);
          }
          deleteNode(selectedNode.id);
        }
      } else {
        deleteNode(selectedNode.id);
      }
    }
    if (event.key === 'Escape') {
      setSelectedNode(null);
    }
  }, [selectedNode, deleteNode, deleteVM]);

  useEffect(() => {
    document.addEventListener('keydown', handleKeyDown);
    return () => document.removeEventListener('keydown', handleKeyDown);
  }, [handleKeyDown]);

  return (
    <div className="w-full h-screen bg-gray-900 relative">
      <ReactFlow
        nodes={nodes.map(node => ({
          ...node,
          data: {
            ...node.data,
            onStart: (vmIdOrAction: string) => {
              console.log('onStart called with:', vmIdOrAction);
              if (vmIdOrAction === 'create-new') {
                console.log('Creating new VM for node:', node.id);
                createVMFromNode(node.id);
              } else {
                console.log('Starting existing VM:', vmIdOrAction);
                startVM(vmIdOrAction);
              }
            },
            onStop: stopVM,
            onDelete: deleteVM,
            onAccess: accessVM
          }
        }))}
        edges={edges}
        onNodesChange={onNodesChange}
        onEdgesChange={onEdgesChange}
        onConnect={onConnect}
        onNodeClick={onNodeClick}
        nodeTypes={nodeTypeComponents}
        fitView
        className="bg-gray-900"
      >
        <Background 
          variant={BackgroundVariant.Dots} 
          gap={20} 
          size={1}
          color="#374151"
        />
        <Controls 
          className="bg-gray-800 border-gray-700"
          showInteractive={false}
        />
        
        {/* Header Panel */}
        <Panel position="top-center" className="bg-gray-800/95 backdrop-blur-sm rounded-lg border border-gray-700 shadow-lg">
          <div className="flex items-center gap-6 px-6 py-3">
            <div className="flex items-center gap-3">
              <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-cyan-400 to-purple-600 flex items-center justify-center">
                <span className="text-white font-bold text-sm">VM</span>
              </div>
              <h1 className="text-xl font-bold bg-gradient-to-r from-cyan-400 via-purple-400 to-pink-400 bg-clip-text text-transparent">
                Lab Nexus
              </h1>
            </div>
            
            <div className="h-6 w-px bg-gray-600"></div>
            
            <div className="flex items-center gap-3">
              <div className="flex items-center gap-2">
                <div className={`w-2 h-2 rounded-full ${isConnected ? 'bg-green-400 animate-pulse' : 'bg-red-400'}`} />
                <span className="text-gray-300 text-sm font-medium">
                  {isConnected ? 'Service Online' : 'Service Offline'}
                </span>
              </div>
              
              {vms.length > 0 && (
                <>
                  <div className="h-4 w-px bg-gray-600"></div>
                  <div className="text-gray-400 text-sm">
                    {vms.filter(vm => vm.status === 'running').length} / {vms.length} VMs Running
                  </div>
                </>
              )}
              
              <div className="h-4 w-px bg-gray-600"></div>
              <button
                onClick={() => setShowNetworkLab(true)}
                className="flex items-center gap-2 px-3 py-1.5 bg-gradient-to-r from-blue-500/20 to-purple-500/20 border border-blue-500/30 rounded-lg text-blue-400 hover:text-blue-300 hover:border-blue-400/50 transition-all text-sm"
              >
                <Network className="w-4 h-4" />
                Network Labs
              </button>
            </div>
          </div>
        </Panel>

        {/* Toolbar Panel */}
        <Toolbar 
          onClearCanvas={clearCanvas}
          nodeCount={nodes.length}
          edgeCount={edges.length}
        />
        
        {/* Node Palette */}
        <NodePalette onNodeAdd={onNodeAdd} />
        
        {/* Properties Panel */}
        <PropertiesPanel 
          node={selectedNode} 
          onClose={() => setSelectedNode(null)}
          onUpdate={updateNodeData}
        />
        
        {/* Status Panel */}
        {error && (
          <Panel position="bottom-center" className="bg-red-500/20 border border-red-500/50 rounded-lg p-3">
            <p className="text-red-300 text-sm">{error}</p>
          </Panel>
        )}
        
        {loading && (
          <Panel position="bottom-right" className="bg-blue-500/20 border border-blue-500/50 rounded-lg p-3">
            <p className="text-blue-300 text-sm">Creating VM...</p>
          </Panel>
        )}
      </ReactFlow>
      
      {/* Network Lab Modal */}
      {showNetworkLab && (
        <NetworkLabComponent onClose={() => setShowNetworkLab(false)} />
      )}
    </div>
  );
}