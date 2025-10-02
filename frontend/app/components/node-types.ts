import { Node, Edge } from '@xyflow/react';

export interface NodeData extends Record<string, any> {
  label: string;
  status?: 'running' | 'stopped' | 'starting' | 'error';
  vmId?: string;
  vncPort?: number;
  pid?: number | null;
  properties?: Record<string, any>;
}

export type CustomNode = Node<NodeData>;
export type CustomEdge = Edge;

export const nodeTypes = {
  VM_NODE: 'vmNode',
  NETWORK_NODE: 'networkNode',
  STORAGE_NODE: 'storageNode',
  INPUT_NODE: 'inputNode',
  OUTPUT_NODE: 'outputNode',
} as const;

export type NodeType = typeof nodeTypes[keyof typeof nodeTypes];

export interface NodeTemplate {
  type: NodeType;
  label: string;
  icon: string;
  defaultData: NodeData;
  description: string;
}

export const nodeTemplates: NodeTemplate[] = [
  {
    type: nodeTypes.VM_NODE,
    label: 'Virtual Machine',
    icon: 'Monitor',
    defaultData: {
      label: 'VM Node',
      status: 'stopped',
      properties: {
        memory: '2GB',
        cpu: '2 cores',
        disk: '20GB'
      }
    },
    description: 'Create and manage virtual machines'
  }
  // Commented out other node types for now
  // {
  //   type: nodeTypes.NETWORK_NODE,
  //   label: 'Network',
  //   icon: 'Network',
  //   defaultData: {
  //     label: 'Network',
  //     properties: {
  //       type: 'bridge',
  //       subnet: '192.168.1.0/24'
  //     }
  //   },
  //   description: 'Network configuration and routing'
  // },
  // {
  //   type: nodeTypes.STORAGE_NODE,
  //   label: 'Storage',
  //   icon: 'HardDrive',
  //   defaultData: {
  //     label: 'Storage',
  //     properties: {
  //       type: 'disk',
  //       size: '100GB'
  //     }
  //   },
  //   description: 'Storage volumes and filesystems'
  // },
  // {
  //   type: nodeTypes.INPUT_NODE,
  //   label: 'Input',
  //   icon: 'ArrowRight',
  //   defaultData: {
  //     label: 'Input',
  //     properties: {
  //       type: 'data'
  //     }
  //   },
  //   description: 'Data input source'
  // },
  // {
  //   type: nodeTypes.OUTPUT_NODE,
  //   label: 'Output',
  //   icon: 'ArrowLeft',
  //   defaultData: {
  //     label: 'Output',
  //     properties: {
  //       type: 'data'
  //     }
  //   },
  //   description: 'Data output destination'
  // }
];