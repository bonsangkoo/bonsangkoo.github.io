import React, { useState } from 'react';
import { Activity, AlertCircle, CheckCircle, Database, Info } from 'lucide-react';

interface StatusIndicatorProps {
  isConnected: boolean;
  status: any;
}

const StatusIndicator: React.FC<StatusIndicatorProps> = ({ isConnected, status }) => {
  const [showDetails, setShowDetails] = useState(false);

  const getStatusIcon = () => {
    if (isConnected) {
      return <CheckCircle size={16} className="status-connected" />;
    } else {
      return <AlertCircle size={16} className="status-disconnected" />;
    }
  };

  const getStatusText = () => {
    if (isConnected) {
      return 'Connected to Revit';
    } else {
      return 'Revit Disconnected';
    }
  };

  const getStatusClass = () => {
    return isConnected ? 'status-indicator connected' : 'status-indicator disconnected';
  };

  return (
    <div className={getStatusClass()}>
      <button
        onClick={() => setShowDetails(!showDetails)}
        className="status-button"
      >
        {getStatusIcon()}
        <span className="status-text">{getStatusText()}</span>
        <Info size={14} className="info-icon" />
      </button>

      {showDetails && (
        <div className="status-details">
          <div className="status-details-header">
            <Database size={16} />
            <span>System Status</span>
          </div>
          
          <div className="status-item">
            <span className="status-label">Revit Connection:</span>
            <span className={`status-value ${isConnected ? 'connected' : 'disconnected'}`}>
              {isConnected ? '✅ Connected' : '❌ Disconnected'}
            </span>
          </div>

          {status && (
            <>
              <div className="status-item">
                <span className="status-label">Revit Version:</span>
                <span className="status-value">
                  {status.revit_version || 'Unknown'}
                </span>
              </div>

              <div className="status-item">
                <span className="status-label">Active Document:</span>
                <span className="status-value">
                  {status.has_active_document 
                    ? (status.document_name || 'Untitled') 
                    : 'No document open'}
                </span>
              </div>
            </>
          )}

          <div className="status-item">
            <span className="status-label">Backend API:</span>
            <span className="status-value connected">✅ Running</span>
          </div>

          <div className="status-item">
            <span className="status-label">LLM Services:</span>
            <span className="status-value connected">✅ Available</span>
          </div>

          {!isConnected && (
            <div className="status-help">
              <h4>Connection Help:</h4>
              <ul>
                <li>Ensure Revit is running</li>
                <li>Install pyRevit add-in</li>
                <li>Check firewall settings</li>
                <li>Restart the application if needed</li>
              </ul>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default StatusIndicator;