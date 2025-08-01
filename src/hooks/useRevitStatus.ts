import { useState, useEffect, useCallback } from 'react';

interface RevitStatus {
  connected: boolean;
  revit_version?: string;
  has_active_document: boolean;
  document_name?: string;
}

export const useRevitStatus = () => {
  const [revitStatus, setRevitStatus] = useState<RevitStatus | null>(null);
  const [isConnected, setIsConnected] = useState(false);
  const [lastUpdate, setLastUpdate] = useState<Date>(new Date());

  const checkStatus = useCallback(async () => {
    try {
      const response = await fetch('/api/revit/status');
      if (response.ok) {
        const status = await response.json();
        setRevitStatus(status);
        setIsConnected(status.connected);
        setLastUpdate(new Date());
      } else {
        setIsConnected(false);
        setRevitStatus(null);
      }
    } catch (error) {
      console.error('Error checking Revit status:', error);
      setIsConnected(false);
      setRevitStatus(null);
    }
  }, []);

  const checkHealth = useCallback(async () => {
    try {
      const response = await fetch('/health');
      if (response.ok) {
        const health = await response.json();
        setIsConnected(health.revit_connected);
      }
    } catch (error) {
      console.error('Error checking health:', error);
      setIsConnected(false);
    }
  }, []);

  useEffect(() => {
    // Initial status check
    checkStatus();
    checkHealth();

    // Set up periodic status checking
    const statusInterval = setInterval(checkStatus, 10000); // Every 10 seconds
    const healthInterval = setInterval(checkHealth, 5000);  // Every 5 seconds

    return () => {
      clearInterval(statusInterval);
      clearInterval(healthInterval);
    };
  }, [checkStatus, checkHealth]);

  return {
    revitStatus,
    isConnected,
    lastUpdate,
    refreshStatus: checkStatus,
  };
};