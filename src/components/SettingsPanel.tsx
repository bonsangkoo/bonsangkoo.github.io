import React from 'react';
import { X, Settings } from 'lucide-react';

interface SettingsPanelProps {
  settings: {
    llmProvider: string;
    model: string;
    autoExecute: boolean;
  };
  onSettingsChange: (settings: any) => void;
  onClose: () => void;
}

const SettingsPanel: React.FC<SettingsPanelProps> = ({
  settings,
  onSettingsChange,
  onClose
}) => {
  const handleProviderChange = (provider: string) => {
    const defaultModels = {
      openai: 'gpt-4',
      anthropic: 'claude-3-sonnet-20240229'
    };
    
    onSettingsChange({
      ...settings,
      llmProvider: provider,
      model: defaultModels[provider as keyof typeof defaultModels] || 'gpt-4'
    });
  };

  const handleModelChange = (model: string) => {
    onSettingsChange({
      ...settings,
      model
    });
  };

  const handleAutoExecuteChange = (autoExecute: boolean) => {
    onSettingsChange({
      ...settings,
      autoExecute
    });
  };

  const getAvailableModels = () => {
    switch (settings.llmProvider) {
      case 'openai':
        return [
          { value: 'gpt-4', label: 'GPT-4' },
          { value: 'gpt-4-turbo-preview', label: 'GPT-4 Turbo' },
          { value: 'gpt-3.5-turbo', label: 'GPT-3.5 Turbo' }
        ];
      case 'anthropic':
        return [
          { value: 'claude-3-opus-20240229', label: 'Claude 3 Opus' },
          { value: 'claude-3-sonnet-20240229', label: 'Claude 3 Sonnet' },
          { value: 'claude-3-haiku-20240307', label: 'Claude 3 Haiku' }
        ];
      default:
        return [];
    }
  };

  return (
    <div className="settings-overlay">
      <div className="settings-panel">
        <div className="settings-header">
          <div className="settings-title">
            <Settings size={20} />
            <h3>Settings</h3>
          </div>
          <button onClick={onClose} className="close-button">
            <X size={20} />
          </button>
        </div>

        <div className="settings-content">
          <div className="setting-group">
            <label className="setting-label">LLM Provider</label>
            <select
              value={settings.llmProvider}
              onChange={(e) => handleProviderChange(e.target.value)}
              className="setting-select"
            >
              <option value="openai">OpenAI</option>
              <option value="anthropic">Anthropic</option>
            </select>
            <p className="setting-description">
              Choose your preferred AI provider for generating Revit commands.
            </p>
          </div>

          <div className="setting-group">
            <label className="setting-label">Model</label>
            <select
              value={settings.model}
              onChange={(e) => handleModelChange(e.target.value)}
              className="setting-select"
            >
              {getAvailableModels().map((model) => (
                <option key={model.value} value={model.value}>
                  {model.label}
                </option>
              ))}
            </select>
            <p className="setting-description">
              Select the specific model to use for command generation.
            </p>
          </div>

          <div className="setting-group">
            <label className="setting-checkbox">
              <input
                type="checkbox"
                checked={settings.autoExecute}
                onChange={(e) => handleAutoExecuteChange(e.target.checked)}
              />
              <span className="checkmark"></span>
              Auto-execute safe commands
            </label>
            <p className="setting-description">
              Automatically execute commands that are deemed safe (read-only operations, simple creations).
              ⚠️ Use with caution - always review generated code.
            </p>
          </div>

          <div className="setting-group">
            <h4>API Configuration</h4>
            <p className="setting-description">
              To use this application, you need to set up your API keys as environment variables:
            </p>
            <div className="api-config">
              <div className="config-item">
                <strong>OpenAI:</strong> Set <code>OPENAI_API_KEY</code> in your environment
              </div>
              <div className="config-item">
                <strong>Anthropic:</strong> Set <code>ANTHROPIC_API_KEY</code> in your environment
              </div>
            </div>
          </div>

          <div className="setting-group">
            <h4>Revit Integration</h4>
            <p className="setting-description">
              For full functionality, ensure Revit is running and pyRevit is installed.
              Commands will be simulated if Revit is not connected.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default SettingsPanel;