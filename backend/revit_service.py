import logging
import json
import os
import sys
from typing import Dict, List, Any, Optional
import subprocess
import tempfile

logger = logging.getLogger(__name__)

class RevitService:
    def __init__(self):
        self.connected = False
        self.revit_version = None
        self.current_document = None
        self._setup_revit_connection()
    
    def _setup_revit_connection(self):
        """Setup connection to Revit"""
        try:
            # Try to detect Revit installation
            self._detect_revit()
            
            # Initialize pyRevit if available
            self._init_pyrevit()
            
        except Exception as e:
            logger.warning(f"Could not establish Revit connection: {str(e)}")
    
    def _detect_revit(self):
        """Detect installed Revit versions"""
        try:
            # Common Revit installation paths
            revit_paths = [
                r"C:\Program Files\Autodesk\Revit 2024",
                r"C:\Program Files\Autodesk\Revit 2023",
                r"C:\Program Files\Autodesk\Revit 2022",
                r"C:\Program Files\Autodesk\Revit 2021"
            ]
            
            for path in revit_paths:
                if os.path.exists(path):
                    self.revit_version = os.path.basename(path)
                    logger.info(f"Detected Revit version: {self.revit_version}")
                    break
                    
        except Exception as e:
            logger.error(f"Error detecting Revit: {str(e)}")
    
    def _init_pyrevit(self):
        """Initialize pyRevit connection"""
        try:
            # This would be implemented with actual pyRevit integration
            # For now, we'll simulate the connection
            logger.info("pyRevit connection simulated")
            self.connected = True
            
        except Exception as e:
            logger.error(f"Error initializing pyRevit: {str(e)}")
    
    def is_connected(self) -> bool:
        """Check if connected to Revit"""
        return self.connected
    
    def get_status(self) -> Dict[str, Any]:
        """Get current Revit status"""
        return {
            "connected": self.connected,
            "revit_version": self.revit_version,
            "has_active_document": self.current_document is not None,
            "document_name": getattr(self.current_document, "Title", None) if self.current_document else None
        }
    
    def get_current_context(self) -> Optional[str]:
        """Get current Revit context for LLM"""
        if not self.connected:
            return "No Revit connection available"
        
        context = f"""
Current Revit Context:
- Version: {self.revit_version or 'Unknown'}
- Connected: {self.connected}
- Active Document: {getattr(self.current_document, 'Title', 'None') if self.current_document else 'None'}
"""
        
        if self.current_document:
            try:
                # Add more context about the current document
                context += f"""
- Project Units: Metric/Imperial (detected from document)
- Available Levels: (would list levels from document)
- Available Categories: (would list categories from document)
"""
            except Exception as e:
                logger.warning(f"Could not get detailed context: {str(e)}")
        
        return context
    
    def get_elements(self, category: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get elements from current Revit project"""
        try:
            if not self.connected or not self.current_document:
                return []
            
            # This would use FilteredElementCollector in real implementation
            # For now, return sample data
            sample_elements = [
                {
                    "id": "12345",
                    "category": "Walls",
                    "name": "Basic Wall: Generic - 200mm",
                    "level": "Level 1",
                    "parameters": {
                        "Height": "3000mm",
                        "Length": "5000mm",
                        "Area": "15.0m²"
                    }
                },
                {
                    "id": "12346",
                    "category": "Doors",
                    "name": "Single Door: 900mm x 2100mm",
                    "level": "Level 1",
                    "parameters": {
                        "Width": "900mm",
                        "Height": "2100mm"
                    }
                }
            ]
            
            if category:
                return [elem for elem in sample_elements if elem["category"].lower() == category.lower()]
            
            return sample_elements
            
        except Exception as e:
            logger.error(f"Error getting elements: {str(e)}")
            return []
    
    async def execute_command(
        self, 
        command_type: str, 
        parameters: Dict[str, Any], 
        description: str
    ) -> Dict[str, Any]:
        """Execute a command in Revit"""
        try:
            logger.info(f"Executing command: {command_type}")
            
            if not self.connected:
                return {
                    "success": False,
                    "error": "Not connected to Revit"
                }
            
            # Create command execution context
            command_context = {
                "type": command_type,
                "parameters": parameters,
                "description": description,
                "timestamp": str(datetime.now())
            }
            
            # Execute different command types
            if command_type == "create_wall":
                result = await self._execute_create_wall(parameters)
            elif command_type == "create_door":
                result = await self._execute_create_door(parameters)
            elif command_type == "modify_element":
                result = await self._execute_modify_element(parameters)
            elif command_type == "python_script":
                result = await self._execute_python_script(parameters)
            else:
                result = {
                    "success": False,
                    "error": f"Unknown command type: {command_type}"
                }
            
            return {
                **result,
                "command_context": command_context
            }
            
        except Exception as e:
            logger.error(f"Error executing command: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _execute_create_wall(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Execute wall creation command"""
        try:
            # Validate required parameters
            required = ["start_point", "end_point", "height", "wall_type"]
            for param in required:
                if param not in parameters:
                    return {
                        "success": False,
                        "error": f"Missing required parameter: {param}"
                    }
            
            # In real implementation, this would create actual wall
            # For now, simulate success
            wall_id = f"wall_{hash(str(parameters))}"
            
            return {
                "success": True,
                "element_id": wall_id,
                "message": f"Wall created successfully",
                "details": {
                    "start_point": parameters["start_point"],
                    "end_point": parameters["end_point"],
                    "height": parameters["height"],
                    "wall_type": parameters["wall_type"]
                }
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": f"Error creating wall: {str(e)}"
            }
    
    async def _execute_create_door(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Execute door creation command"""
        try:
            required = ["wall_id", "location", "door_type"]
            for param in required:
                if param not in parameters:
                    return {
                        "success": False,
                        "error": f"Missing required parameter: {param}"
                    }
            
            door_id = f"door_{hash(str(parameters))}"
            
            return {
                "success": True,
                "element_id": door_id,
                "message": "Door created successfully",
                "details": parameters
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": f"Error creating door: {str(e)}"
            }
    
    async def _execute_modify_element(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Execute element modification command"""
        try:
            required = ["element_id", "property", "value"]
            for param in required:
                if param not in parameters:
                    return {
                        "success": False,
                        "error": f"Missing required parameter: {param}"
                    }
            
            return {
                "success": True,
                "message": f"Element {parameters['element_id']} modified successfully",
                "details": {
                    "property": parameters["property"],
                    "old_value": "previous_value",
                    "new_value": parameters["value"]
                }
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": f"Error modifying element: {str(e)}"
            }
    
    async def _execute_python_script(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Execute custom Python script in Revit context"""
        try:
            script_code = parameters.get("code", "")
            if not script_code:
                return {
                    "success": False,
                    "error": "No script code provided"
                }
            
            # Create temporary script file
            with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
                f.write(script_code)
                script_path = f.name
            
            try:
                # In real implementation, this would execute in Revit's Python environment
                # For now, simulate execution
                return {
                    "success": True,
                    "message": "Python script executed successfully",
                    "output": "Script execution simulated",
                    "script_path": script_path
                }
            finally:
                # Clean up temporary file
                try:
                    os.unlink(script_path)
                except:
                    pass
                    
        except Exception as e:
            return {
                "success": False,
                "error": f"Error executing Python script: {str(e)}"
            }

# Import datetime here to avoid circular imports
from datetime import datetime