import React from 'react';
import { Plus } from 'lucide-react';
import { nodeTemplates, type NodeTemplate } from './node-types';

interface NodePaletteProps {
  onNodeAdd: (template: NodeTemplate) => void;
}

export const NodePalette: React.FC<NodePaletteProps> = ({ onNodeAdd }) => {
  // Only show VM node for now
  const vmTemplate = nodeTemplates.find(t => t.type === 'vmNode');
  
  return (
    <div className="absolute left-4 top-4 z-10 bg-gray-800/95 backdrop-blur-sm rounded-lg border border-gray-700 p-3 w-[200px]">
      <h3 className="text-white font-medium mb-2 flex items-center gap-2 text-sm">
        <Plus className="w-4 h-4" />
        Add VM
      </h3>
      
      {vmTemplate && (
        <button
          onClick={() => onNodeAdd(vmTemplate)}
          className="w-full text-left p-2 rounded-lg bg-cyan-600/20 hover:bg-cyan-600/30 border border-cyan-600/30 hover:border-cyan-500 transition-all duration-200 group"
        >
          <div className="flex items-center gap-2">
            <div className="w-6 h-6 rounded bg-cyan-600/50 flex items-center justify-center group-hover:bg-cyan-500/50 transition-colors">
              <span className="text-xs text-cyan-200">VM</span>
            </div>
            <div className="flex-1">
              <div className="text-white text-sm font-medium">Virtual Machine</div>
            </div>
          </div>
        </button>
      )}
      
      <div className="mt-2 pt-2 border-t border-gray-700">
        <div className="text-xs text-gray-500">
          Click to add VM node, then click "Create VM" to start
        </div>
      </div>
    </div>
  );
};