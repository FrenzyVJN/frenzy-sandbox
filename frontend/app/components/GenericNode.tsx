import React from 'react';
import { Handle, Position } from '@xyflow/react';
import { Network, HardDrive, ArrowRight, ArrowLeft } from 'lucide-react';
import type { NodeData } from './node-types';

interface GenericNodeProps {
  data: NodeData;
  selected: boolean;
  type: 'network' | 'storage' | 'input' | 'output';
}

export const GenericNode: React.FC<GenericNodeProps> = ({ data, selected, type }) => {
  const getIcon = () => {
    switch (type) {
      case 'network': return <Network className="w-5 h-5 text-green-400" />;
      case 'storage': return <HardDrive className="w-5 h-5 text-orange-400" />;
      case 'input': return <ArrowRight className="w-5 h-5 text-blue-400" />;
      case 'output': return <ArrowLeft className="w-5 h-5 text-purple-400" />;
      default: return null;
    }
  };

  const getColorScheme = () => {
    switch (type) {
      case 'network': return {
        border: 'border-green-400',
        bg: 'bg-green-400/10',
        text: 'text-green-400'
      };
      case 'storage': return {
        border: 'border-orange-400',
        bg: 'bg-orange-400/10',
        text: 'text-orange-400'
      };
      case 'input': return {
        border: 'border-blue-400',
        bg: 'bg-blue-400/10',
        text: 'text-blue-400'
      };
      case 'output': return {
        border: 'border-purple-400',
        bg: 'bg-purple-400/10',
        text: 'text-purple-400'
      };
      default: return {
        border: 'border-gray-400',
        bg: 'bg-gray-400/10',
        text: 'text-gray-400'
      };
    }
  };

  const colors = getColorScheme();

  return (
    <div className={`
      relative bg-gray-800 rounded-lg border-2 transition-all duration-200
      ${selected ? 'border-cyan-400 shadow-lg shadow-cyan-400/20' : colors.border}
      min-w-[180px] min-h-[100px]
    `}>
      {/* Connection handles */}
      {type !== 'output' && (
        <Handle type="source" position={Position.Right} className="w-3 h-3 bg-purple-400" />
      )}
      {type !== 'input' && (
        <Handle type="target" position={Position.Left} className="w-3 h-3 bg-purple-400" />
      )}
      
      {/* Header */}
      <div className={`flex items-center gap-2 p-3 border-b border-gray-700 ${colors.bg}`}>
        {getIcon()}
        <span className="text-white font-medium text-sm">{data.label}</span>
      </div>
      
      {/* Content */}
      <div className="p-3">
        {data.properties && (
          <div className="space-y-1">
            {Object.entries(data.properties).map(([key, value]) => (
              <div key={key} className="text-xs text-gray-400">
                <span className="capitalize">{key}:</span>{' '}
                <span className={colors.text}>{String(value)}</span>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};