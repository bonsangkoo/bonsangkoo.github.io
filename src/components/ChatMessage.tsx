import React, { useState } from 'react';
import { User, Bot, System, Code, Play, Copy, CheckCircle } from 'lucide-react';
import ReactMarkdown from 'react-markdown';

interface Message {
  id: string;
  role: 'user' | 'assistant' | 'system';
  content: string;
  timestamp: Date;
  commandData?: any;
}

interface ChatMessageProps {
  message: Message;
  onExecuteCommand?: (commandData: any) => void;
  isExecuting?: boolean;
}

const ChatMessage: React.FC<ChatMessageProps> = ({ 
  message, 
  onExecuteCommand, 
  isExecuting = false 
}) => {
  const [copied, setCopied] = useState(false);

  const getIcon = () => {
    switch (message.role) {
      case 'user':
        return <User size={20} />;
      case 'assistant':
        return <Bot size={20} />;
      case 'system':
        return <System size={20} />;
      default:
        return <Bot size={20} />;
    }
  };

  const getRoleColor = () => {
    switch (message.role) {
      case 'user':
        return 'user-message';
      case 'assistant':
        return 'assistant-message';
      case 'system':
        return 'system-message';
      default:
        return 'assistant-message';
    }
  };

  const copyToClipboard = async (text: string) => {
    try {
      await navigator.clipboard.writeText(text);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch (err) {
      console.error('Failed to copy text:', err);
    }
  };

  const formatTimestamp = (timestamp: Date) => {
    return timestamp.toLocaleTimeString([], { 
      hour: '2-digit', 
      minute: '2-digit' 
    });
  };

  return (
    <div className={`message ${getRoleColor()}`}>
      <div className="message-header">
        <div className="message-icon">
          {getIcon()}
        </div>
        <span className="message-role">
          {message.role === 'user' ? 'You' : 
           message.role === 'assistant' ? 'AI Assistant' : 'System'}
        </span>
        <span className="message-timestamp">
          {formatTimestamp(message.timestamp)}
        </span>
      </div>

      <div className="message-content">
        <ReactMarkdown>{message.content}</ReactMarkdown>

        {message.commandData && message.commandData.type === 'command' && (
          <div className="command-block">
            <div className="command-header">
              <Code size={16} />
              <span>Generated Revit Command</span>
              <button
                onClick={() => copyToClipboard(message.commandData.command)}
                className="copy-button"
              >
                {copied ? <CheckCircle size={16} /> : <Copy size={16} />}
              </button>
            </div>
            <pre className="command-code">
              <code>{message.commandData.command}</code>
            </pre>
            {message.commandData.canExecute && onExecuteCommand && (
              <div className="command-actions">
                <button
                  onClick={() => onExecuteCommand(message.commandData)}
                  disabled={isExecuting}
                  className="execute-button"
                >
                  <Play size={16} />
                  {isExecuting ? 'Executing...' : 'Execute in Revit'}
                </button>
                <div className="command-warning">
                  ⚠️ Review the code before execution
                </div>
              </div>
            )}
            {!message.commandData.canExecute && (
              <div className="command-warning">
                ⚠️ Revit connection required to execute commands
              </div>
            )}
          </div>
        )}

        {message.commandData && message.commandData.type === 'execution_result' && (
          <div className="execution-result">
            <div className="result-header">
              <CheckCircle size={16} />
              <span>Execution Result</span>
            </div>
            <div className="result-content">
              <pre>{JSON.stringify(message.commandData.result, null, 2)}</pre>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default ChatMessage;