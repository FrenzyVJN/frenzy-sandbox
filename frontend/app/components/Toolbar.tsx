import React from 'react';
import { 
  Save, 
  Upload, 
  Download, 
  Trash2, 
  RotateCcw, 
  Zap,
  Layers,
  Grid3X3,
  Info
} from 'lucide-react';

interface ToolbarProps {
  onClearCanvas: () => void;
  onSaveLayout?: () => void;
  onLoadLayout?: () => void;
  nodeCount: number;
  edgeCount: number;
}

export const Toolbar: React.FC<ToolbarProps> = ({ 
  onClearCanvas, 
  onSaveLayout, 
  onLoadLayout,
  nodeCount,
  edgeCount 
}) => {
  return (
    <div className="absolute top-4 right-4 z-10 bg-gray-800/95 backdrop-blur-sm rounded-lg border border-gray-700 p-3">
      <div className="flex flex-col gap-3">
        {/* Main actions */}
        <div className="flex gap-2">
          <button 
            onClick={onClearCanvas}
            className="group relative p-2 rounded-lg bg-red-600/20 hover:bg-red-600/30 border border-red-600/30 text-red-400 hover:text-red-300 transition-all duration-200"
            title="Clear Canvas"
          >
            <Trash2 className="w-4 h-4" />
          </button>
          
          {onSaveLayout && (
            <button 
              onClick={onSaveLayout}
              className="group relative p-2 rounded-lg bg-blue-600/20 hover:bg-blue-600/30 border border-blue-600/30 text-blue-400 hover:text-blue-300 transition-all duration-200"
              title="Save Layout"
            >
              <Save className="w-4 h-4" />
            </button>
          )}
          
          {onLoadLayout && (
            <button 
              onClick={onLoadLayout}
              className="group relative p-2 rounded-lg bg-green-600/20 hover:bg-green-600/30 border border-green-600/30 text-green-400 hover:text-green-300 transition-all duration-200"
              title="Load Layout"
            >
              <Upload className="w-4 h-4" />
            </button>
          )}

          <button 
            className="group relative p-2 rounded-lg bg-purple-600/20 hover:bg-purple-600/30 border border-purple-600/30 text-purple-400 hover:text-purple-300 transition-all duration-200"
            title="Auto Layout"
          >
            <Layers className="w-4 h-4" />
          </button>
        </div>

        {/* Stats */}
        <div className="border-t border-gray-700 pt-3">
          <div className="flex items-center gap-3 text-xs">
            <div className="flex items-center gap-1 text-gray-400">
              <Grid3X3 className="w-3 h-3" />
              <span>{nodeCount} nodes</span>
            </div>
            <div className="flex items-center gap-1 text-gray-400">
              <Zap className="w-3 h-3" />
              <span>{edgeCount} connections</span>
            </div>
          </div>
        </div>

        {/* Help */}
        <div className="border-t border-gray-700 pt-3">
          <div className="text-xs text-gray-500 space-y-1">
            <div className="flex items-center gap-2">
              <Info className="w-3 h-3" />
              <span>Tips:</span>
            </div>
            <div>• Drag nodes from palette</div>
            <div>• Click node to see properties</div>
            <div>• Connect nodes by dragging</div>
            <div>• Press Del to remove selected</div>
          </div>
        </div>
      </div>
    </div>
  );
};