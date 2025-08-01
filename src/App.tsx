import React, { useState, useEffect, useRef } from 'react';
import { Send, Settings, Activity, Database, Code, AlertCircle, CheckCircle } from 'lucide-react';
import ChatMessage from './components/ChatMessage';
import CommandOutput from './components/CommandOutput';
import SettingsPanel from './components/SettingsPanel';
import StatusIndicator from './components/StatusIndicator';
import { useLLMChat } from './hooks/useLLMChat';
import { useRevitStatus } from './hooks/useRevitStatus';
import './App.css';

interface Message {
  id: string;
  role: 'user' | 'assistant' | 'system';
  content: string;
  timestamp: Date;
  commandData?: any;
}

function App() {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: '1',
      role: 'system',
      content: 'Welcome! I can help you create and execute Revit commands using AI. Just describe what you want to do in plain English.',
      timestamp: new Date()
    }
  ]);
  
  const [inputMessage, setInputMessage] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [showSettings, setShowSettings] = useState(false);
  const [settings, setSettings] = useState({
    llmProvider: 'openai',
    model: 'gpt-4',
    autoExecute: false
  });

  const messagesEndRef = useRef<HTMLDivElement>(null);
  const { generateCommand, chatWithLLM } = useLLMChat();
  const { revitStatus, isConnected } = useRevitStatus();

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const addMessage = (role: 'user' | 'assistant' | 'system', content: string, commandData?: any) => {
    const newMessage: Message = {
      id: Date.now().toString(),
      role,
      content,
      timestamp: new Date(),
      commandData
    };
    setMessages(prev => [...prev, newMessage]);
  };

  const handleSendMessage = async () => {
    if (!inputMessage.trim() || isLoading) return;

    const userMessage = inputMessage.trim();
    setInputMessage('');
    addMessage('user', userMessage);
    setIsLoading(true);

    try {
      // Check if this looks like a Revit command request
      const isRevitCommand = /\b(create|build|add|make|place|modify|change|wall|door|window|room|floor|ceiling|family|element)\b/i.test(userMessage);

      if (isRevitCommand) {
        // Generate Revit command
        const response = await generateCommand({
          prompt: userMessage,
          llm_provider: settings.llmProvider,
          model: settings.model
        });

        if (response.success) {
          addMessage('assistant', response.explanation || 'Command generated successfully', {
            type: 'command',
            command: response.command,
            canExecute: isConnected
          });
        } else {
          addMessage('assistant', `Error generating command: ${response.error}`);
        }
      } else {
        // General chat
        const chatMessages = messages
          .filter(m => m.role !== 'system')
          .map(m => ({ role: m.role, content: m.content }));
        
        chatMessages.push({ role: 'user', content: userMessage });

        const response = await chatWithLLM(chatMessages, settings.llmProvider, settings.model);
        
        if (response.success) {
          addMessage('assistant', response.response);
        } else {
          addMessage('assistant', `Error: ${response.error}`);
        }
      }
    } catch (error) {
      addMessage('assistant', `Error: ${error instanceof Error ? error.message : 'Unknown error occurred'}`);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  const executeCommand = async (commandData: any) => {
    try {
      setIsLoading(true);
      addMessage('system', 'Executing command in Revit...');

      const response = await fetch('/api/execute-command', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          command_type: 'python_script',
          parameters: { code: commandData.command },
          description: 'LLM generated command'
        })
      });

      const result = await response.json();

      if (result.success) {
        addMessage('system', `✅ Command executed successfully: ${result.message}`, {
          type: 'execution_result',
          result
        });
      } else {
        addMessage('system', `❌ Command execution failed: ${result.error}`);
      }
    } catch (error) {
      addMessage('system', `❌ Execution error: ${error instanceof Error ? error.message : 'Unknown error'}`);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="app">
      <header className="app-header">
        <div className="header-left">
          <h1>Revit LLM Assistant</h1>
          <StatusIndicator 
            isConnected={isConnected} 
            status={revitStatus}
          />
        </div>
        <div className="header-right">
          <button
            onClick={() => setShowSettings(!showSettings)}
            className="settings-button"
          >
            <Settings size={20} />
          </button>
        </div>
      </header>

      <main className="app-main">
        {showSettings && (
          <SettingsPanel
            settings={settings}
            onSettingsChange={setSettings}
            onClose={() => setShowSettings(false)}
          />
        )}

        <div className="chat-container">
          <div className="messages-container">
            {messages.map((message) => (
              <ChatMessage
                key={message.id}
                message={message}
                onExecuteCommand={executeCommand}
                isExecuting={isLoading}
              />
            ))}
            {isLoading && (
              <div className="loading-indicator">
                <div className="loading-dots">
                  <span></span>
                  <span></span>
                  <span></span>
                </div>
                <span>Processing...</span>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          <div className="input-container">
            <div className="input-wrapper">
              <textarea
                value={inputMessage}
                onChange={(e) => setInputMessage(e.target.value)}
                onKeyPress={handleKeyPress}
                placeholder="Describe what you want to do in Revit... (e.g., 'Create a wall between these two points')"
                rows={1}
                disabled={isLoading}
                className="message-input"
              />
              <button
                onClick={handleSendMessage}
                disabled={!inputMessage.trim() || isLoading}
                className="send-button"
              >
                <Send size={20} />
              </button>
            </div>
            <div className="input-hint">
              💡 Try: "Create a wall", "Add a door to the selected wall", "Change wall height to 4 meters"
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}

export default App;