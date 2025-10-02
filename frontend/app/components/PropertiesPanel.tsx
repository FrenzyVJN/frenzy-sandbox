import React from 'react';
import { X, Settings, Monitor, Network, HardDrive, ArrowRight, ArrowLeft } from 'lucide-react';
import type { CustomNode } from './node-types';

interface PropertiesPanelProps {
  node: CustomNode | null;
  onClose: () => void;
  onUpdate: (nodeId: string, data: Partial<CustomNode['data']>) => void;
}

export const PropertiesPanel: React.FC<PropertiesPanelProps> = ({ node, onClose, onUpdate }) => {
  if (!node) return null;

  const getIcon = () => {
    switch (node.type) {
      case 'vmNode': return <Monitor className="w-5 h-5 text-cyan-400" />;
      case 'networkNode': return <Network className="w-5 h-5 text-green-400" />;
      case 'storageNode': return <HardDrive className="w-5 h-5 text-orange-400" />;
      case 'inputNode': return <ArrowRight className="w-5 h-5 text-blue-400" />;
      case 'outputNode': return <ArrowLeft className="w-5 h-5 text-purple-400" />;
      default: return <Settings className="w-5 h-5 text-gray-400" />;
    }
  };

  const handleLabelChange = (newLabel: string) => {
    onUpdate(node.id, { label: newLabel });
  };

  const handlePropertyChange = (key: string, value: string) => {
    const properties = { ...node.data.properties };
    properties[key] = value;
    onUpdate(node.id, { properties });
  };

  return (
    <div className="absolute right-4 top-4 z-10 bg-gray-800/95 backdrop-blur-sm rounded-lg border border-gray-700 p-4 min-w-[300px] max-w-[400px]">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-2">
          {getIcon()}
          <h3 className="text-white font-medium">Node Properties</h3>
        </div>
        <button
          onClick={onClose}
          className="p-1 rounded bg-gray-700 hover:bg-gray-600 text-gray-300 transition-colors"
        >
          <X className="w-4 h-4" />
        </button>
      </div>

      <div className="space-y-4">
        {/* Node Label */}
        <div>
          <label className="block text-sm font-medium text-gray-300 mb-2">
            Node Label
          </label>
          <input
            type="text"
            value={node.data.label}
            onChange={(e) => handleLabelChange(e.target.value)}
            className="w-full px-3 py-2 bg-gray-700 border border-gray-600 rounded-lg text-white text-sm focus:outline-none focus:border-cyan-400 transition-colors"
          />
        </div>

        {/* Node ID */}
        <div>
          <label className="block text-sm font-medium text-gray-300 mb-2">
            Node ID
          </label>
          <input
            type="text"
            value={node.id}
            disabled
            className="w-full px-3 py-2 bg-gray-600 border border-gray-600 rounded-lg text-gray-400 text-sm cursor-not-allowed"
          />
        </div>

        {/* VM-specific properties */}
        {node.type === 'vmNode' && (
          <div className="space-y-3">
            <div className="border-t border-gray-700 pt-3">
              <h4 className="text-sm font-medium text-gray-300 mb-3">VM Information</h4>
              
              {node.data.vmId && (
                <div className="mb-3">
                  <label className="block text-xs text-gray-400 mb-1">VM ID</label>
                  <div className="text-xs text-cyan-400 font-mono">{node.data.vmId}</div>
                </div>
              )}
              
              {node.data.status && (
                <div className="mb-3">
                  <label className="block text-xs text-gray-400 mb-1">Status</label>
                  <div className={`text-xs font-medium ${
                    node.data.status === 'running' ? 'text-green-400' :
                    node.data.status === 'stopped' ? 'text-yellow-400' :
                    node.data.status === 'error' ? 'text-red-400' : 'text-gray-400'
                  }`}>
                    {node.data.status}
                  </div>
                </div>
              )}

              {node.data.vncPort && (
                <div className="mb-3">
                  <label className="block text-xs text-gray-400 mb-1">VNC Port</label>
                  <div className="text-xs text-purple-400">{node.data.vncPort}</div>
                </div>
              )}

              {node.data.pid && (
                <div className="mb-3">
                  <label className="block text-xs text-gray-400 mb-1">Process ID</label>
                  <div className="text-xs text-orange-400">{node.data.pid}</div>
                </div>
              )}
            </div>
          </div>
        )}

        {/* Generic properties */}
        {node.data.properties && Object.keys(node.data.properties).length > 0 && (
          <div className="border-t border-gray-700 pt-3">
            <h4 className="text-sm font-medium text-gray-300 mb-3">Properties</h4>
            <div className="space-y-2">
              {Object.entries(node.data.properties).map(([key, value]) => (
                <div key={key}>
                  <label className="block text-xs font-medium text-gray-400 mb-1 capitalize">
                    {key}
                  </label>
                  <input
                    type="text"
                    value={String(value)}
                    onChange={(e) => handlePropertyChange(key, e.target.value)}
                    className="w-full px-2 py-1 bg-gray-700 border border-gray-600 rounded text-white text-xs focus:outline-none focus:border-cyan-400 transition-colors"
                  />
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Position */}
        <div className="border-t border-gray-700 pt-3">
          <h4 className="text-sm font-medium text-gray-300 mb-3">Position</h4>
          <div className="grid grid-cols-2 gap-2">
            <div>
              <label className="block text-xs text-gray-400 mb-1">X</label>
              <input
                type="number"
                value={Math.round(node.position.x)}
                disabled
                className="w-full px-2 py-1 bg-gray-600 border border-gray-600 rounded text-gray-400 text-xs cursor-not-allowed"
              />
            </div>
            <div>
              <label className="block text-xs text-gray-400 mb-1">Y</label>
              <input
                type="number"
                value={Math.round(node.position.y)}
                disabled
                className="w-full px-2 py-1 bg-gray-600 border border-gray-600 rounded text-gray-400 text-xs cursor-not-allowed"
              />
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};