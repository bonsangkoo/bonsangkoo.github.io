import { useState, useCallback } from 'react';

interface CommandRequest {
  prompt: string;
  context?: string;
  llm_provider?: string;
  model?: string;
}

interface CommandResponse {
  success: boolean;
  command?: string;
  explanation?: string;
  error?: string;
}

interface ChatResponse {
  success: boolean;
  response?: string;
  error?: string;
}

export const useLLMChat = () => {
  const [isGenerating, setIsGenerating] = useState(false);

  const generateCommand = useCallback(async (request: CommandRequest): Promise<CommandResponse> => {
    setIsGenerating(true);
    try {
      const response = await fetch('/api/generate-command', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(request),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      return data;
    } catch (error) {
      console.error('Error generating command:', error);
      return {
        success: false,
        error: error instanceof Error ? error.message : 'Unknown error occurred',
      };
    } finally {
      setIsGenerating(false);
    }
  }, []);

  const chatWithLLM = useCallback(async (
    messages: Array<{ role: string; content: string }>,
    provider: string = 'openai',
    model: string = 'gpt-4'
  ): Promise<ChatResponse> => {
    try {
      const response = await fetch('/api/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ messages, provider, model }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      return data;
    } catch (error) {
      console.error('Error in chat:', error);
      return {
        success: false,
        error: error instanceof Error ? error.message : 'Unknown error occurred',
      };
    }
  }, []);

  return {
    generateCommand,
    chatWithLLM,
    isGenerating,
  };
};