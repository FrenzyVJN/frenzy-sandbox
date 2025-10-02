import React from 'react';
import { Handle, Position } from '@xyflow/react';
import { Monitor, Play, Square, Trash2, Settings } from 'lucide-react';
import type { NodeData } from './node-types';

interface VMNodeProps {
  data: NodeData;
  selected: boolean;
}

export const VMNode: React.FC<VMNodeProps> = ({ data, selected }) => {
  // Extract functions from data since ReactFlow passes them there
  const { onStart, onStop, onDelete, onAccess } = data as any;
  const getStatusColor = (status?: string) => {
    switch (status) {
      case 'running': return 'bg-green-500';
      case 'stopped': return 'bg-gray-500';
      case 'starting': return 'bg-yellow-500';
      case 'error': return 'bg-red-500';
      default: return 'bg-gray-400';
    }
  };

  const getStatusBorder = (status?: string) => {
    switch (status) {
      case 'running': return 'border-green-400';
      case 'stopped': return 'border-gray-400';
      case 'starting': return 'border-yellow-400';
      case 'error': return 'border-red-400';
      default: return 'border-gray-400';
    }
  };

  return (
    <div className={`
      relative bg-gray-800 rounded-lg border-2 transition-all duration-200
      ${selected ? 'border-cyan-400 shadow-lg shadow-cyan-400/20' : getStatusBorder(data.status)}
      min-w-[200px] min-h-[120px]
    `}>
      {/* Connection handles */}
      <Handle type="target" position={Position.Left} className="w-3 h-3 bg-purple-400" />
      <Handle type="source" position={Position.Right} className="w-3 h-3 bg-purple-400" />
      
      {/* Header */}
      <div className="flex items-center gap-2 p-3 border-b border-gray-700">
        <Monitor className="w-5 h-5 text-cyan-400" />
        <span className="text-white font-medium text-sm">{data.label}</span>
        <div className={`w-2 h-2 rounded-full ${getStatusColor(data.status)} ml-auto`} />
      </div>
      
      {/* Content */}
      <div className="p-3 space-y-2">
        <div className="text-xs text-gray-400">
          <div>Status: <span className="text-white">{data.status || 'unknown'}</span></div>
          {data.vncPort && <div>VNC: <span className="text-cyan-400">{data.vncPort}</span></div>}
          {data.pid && <div>PID: <span className="text-purple-400">{data.pid}</span></div>}
        </div>
        
        {/* Action buttons */}
        <div className="flex gap-1 pt-2">
          {!data.vmId ? (
            // Show Create VM button for new nodes
            <button
              onClick={() => {
                console.log('Create VM button clicked!', { onStart, data });
                if (onStart) {
                  onStart('create-new');
                } else {
                  console.error('No onStart function provided');
                }
              }}
              className="w-full flex items-center justify-center gap-1 px-2 py-1 bg-cyan-600 hover:bg-cyan-500 rounded text-white text-xs transition-colors cursor-pointer"
            >
              <Play className="w-3 h-3" />
              Create VM
            </button>
          ) : (
            // Show VM control buttons for existing VMs
            <>
              {data.status === 'stopped' && onStart && (
                <button
                  onClick={() => onStart(data.vmId!)}
                  className="flex-1 flex items-center justify-center gap-1 px-2 py-1 bg-green-600 hover:bg-green-500 rounded text-white text-xs transition-colors"
                >
                  <Play className="w-3 h-3" />
                  Start
                </button>
              )}
              
              {data.status === 'running' && (
                <>
                  {onAccess && (
                    <button
                      onClick={() => onAccess(data.vmId!)}
                      className="flex-1 flex items-center justify-center gap-1 px-2 py-1 bg-blue-600 hover:bg-blue-500 rounded text-white text-xs transition-colors"
                    >
                      <Settings className="w-3 h-3" />
                      Access
                    </button>
                  )}
                  {onStop && (
                    <button
                      onClick={() => onStop(data.vmId!)}
                      className="flex-1 flex items-center justify-center gap-1 px-2 py-1 bg-yellow-600 hover:bg-yellow-500 rounded text-white text-xs transition-colors"
                    >
                      <Square className="w-3 h-3" />
                      Stop
                    </button>
                  )}
                </>
              )}
              
              {onDelete && (
                <button
                  onClick={() => onDelete(data.vmId!)}
                  className="flex items-center justify-center gap-1 px-2 py-1 bg-red-600 hover:bg-red-500 rounded text-white text-xs transition-colors"
                >
                  <Trash2 className="w-3 h-3" />
                </button>
              )}
            </>
          )}
        </div>
      </div>
    </div>
  );
};