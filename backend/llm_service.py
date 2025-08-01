import openai
import anthropic
import os
import json
import logging
from typing import Dict, List, Any, Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)

class LLMService:
    def __init__(self):
        self.openai_client = None
        self.anthropic_client = None
        
        # Initialize OpenAI client
        openai_api_key = os.getenv("OPENAI_API_KEY")
        if openai_api_key:
            self.openai_client = openai.OpenAI(api_key=openai_api_key)
            logger.info("OpenAI client initialized")
        
        # Initialize Anthropic client
        anthropic_api_key = os.getenv("ANTHROPIC_API_KEY")
        if anthropic_api_key:
            self.anthropic_client = anthropic.Anthropic(api_key=anthropic_api_key)
            logger.info("Anthropic client initialized")
        
        # Revit command templates and context
        self.revit_context = self._load_revit_context()
    
    def is_available(self) -> bool:
        """Check if any LLM service is available"""
        return self.openai_client is not None or self.anthropic_client is not None
    
    def _load_revit_context(self) -> str:
        """Load Revit API context and examples"""
        return """
You are an expert Revit API developer. You help users create Revit commands using the Revit API.

Key Revit API Concepts:
- Document: The current Revit project
- Transaction: Required for modifying the model
- FilteredElementCollector: For retrieving elements
- FamilyInstance: For placing family instances
- Wall, Floor, Ceiling: Basic building elements
- Parameters: Element properties
- Categories: Element classifications

Common Command Patterns:

1. Creating Elements:
```python
# Create a wall
with Transaction(doc, "Create Wall") as t:
    t.Start()
    line = Line.CreateBound(start_point, end_point)
    wall = Wall.Create(doc, line, level_id, False)
    t.Commit()
```

2. Selecting Elements:
```python
# Get all walls
walls = FilteredElementCollector(doc).OfCategory(BuiltInCategory.OST_Walls).ToElements()
```

3. Modifying Parameters:
```python
# Set parameter value
element.get_Parameter(BuiltInParameter.WALL_HEIGHT_TYPE).Set(level_id)
```

4. Creating Family Instances:
```python
# Place family instance
family_symbol.Activate()
instance = doc.Create.NewFamilyInstance(point, family_symbol, level, StructuralType.NonStructural)
```

Always provide:
1. Complete, executable Python code
2. Proper error handling
3. Transaction management
4. Clear comments explaining each step
5. Parameter validation
"""
    
    async def generate_revit_command(
        self, 
        prompt: str, 
        context: Optional[str] = None,
        provider: str = "openai",
        model: str = "gpt-4"
    ) -> Dict[str, Any]:
        """Generate a Revit command based on user prompt"""
        try:
            system_prompt = f"""
{self.revit_context}

Additional Context: {context or 'No additional context provided'}

Generate a complete Revit API command based on the user's request. Respond with a JSON object containing:
1. "command": The complete Python code
2. "explanation": Step-by-step explanation of what the code does
3. "parameters": List of required parameters and their types
4. "safety_notes": Any important safety considerations

Ensure the code is production-ready and follows Revit API best practices.
"""
            
            if provider == "openai" and self.openai_client:
                response = await self._generate_with_openai(system_prompt, prompt, model)
            elif provider == "anthropic" and self.anthropic_client:
                response = await self._generate_with_anthropic(system_prompt, prompt, model)
            else:
                return {
                    "success": False,
                    "error": f"Provider '{provider}' not available or not configured"
                }
            
            return {
                "success": True,
                **response
            }
            
        except Exception as e:
            logger.error(f"Error generating command: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _generate_with_openai(self, system_prompt: str, user_prompt: str, model: str) -> Dict[str, Any]:
        """Generate command using OpenAI"""
        try:
            response = self.openai_client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.1,
                max_tokens=2000
            )
            
            content = response.choices[0].message.content
            
            # Try to parse JSON response
            try:
                result = json.loads(content)
                return result
            except json.JSONDecodeError:
                # If not JSON, treat as plain command
                return {
                    "command": content,
                    "explanation": "Generated Revit command",
                    "parameters": [],
                    "safety_notes": "Please review code before execution"
                }
                
        except Exception as e:
            raise Exception(f"OpenAI API error: {str(e)}")
    
    async def _generate_with_anthropic(self, system_prompt: str, user_prompt: str, model: str) -> Dict[str, Any]:
        """Generate command using Anthropic"""
        try:
            response = self.anthropic_client.messages.create(
                model=model,
                system=system_prompt,
                messages=[
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.1,
                max_tokens=2000
            )
            
            content = response.content[0].text
            
            # Try to parse JSON response
            try:
                result = json.loads(content)
                return result
            except json.JSONDecodeError:
                # If not JSON, treat as plain command
                return {
                    "command": content,
                    "explanation": "Generated Revit command",
                    "parameters": [],
                    "safety_notes": "Please review code before execution"
                }
                
        except Exception as e:
            raise Exception(f"Anthropic API error: {str(e)}")
    
    async def chat(self, messages: List[Dict[str, str]], provider: str = "openai", model: str = "gpt-4") -> Dict[str, Any]:
        """General chat functionality"""
        try:
            if provider == "openai" and self.openai_client:
                response = self.openai_client.chat.completions.create(
                    model=model,
                    messages=messages,
                    temperature=0.7,
                    max_tokens=1000
                )
                return {
                    "success": True,
                    "response": response.choices[0].message.content
                }
            elif provider == "anthropic" and self.anthropic_client:
                # Convert messages for Anthropic format
                system_message = ""
                user_messages = []
                
                for msg in messages:
                    if msg["role"] == "system":
                        system_message = msg["content"]
                    else:
                        user_messages.append(msg)
                
                response = self.anthropic_client.messages.create(
                    model=model,
                    system=system_message,
                    messages=user_messages,
                    temperature=0.7,
                    max_tokens=1000
                )
                return {
                    "success": True,
                    "response": response.content[0].text
                }
            else:
                return {
                    "success": False,
                    "error": f"Provider '{provider}' not available"
                }
                
        except Exception as e:
            logger.error(f"Error in chat: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }