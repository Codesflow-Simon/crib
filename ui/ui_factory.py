"""Factory for creating UI instances."""

from typing import Optional
from ui.ui import UI
from ui.cli_ui import CLIUI
from ui.gui_ui import GUIUI


class UIFactory:
    """Factory for creating UI instances."""
    
    @staticmethod
    def create_ui(ui_type: str, config: Optional[dict] = None) -> UI:
        """
        Create a UI of the specified type.
        
        Args:
            ui_type: Type of UI ('cli', 'gui', etc.)
            config: Optional configuration dictionary
        
        Returns:
            UI instance
        """
        if config is None:
            config = {}
        
        ui_type = ui_type.lower()
        
        if ui_type == 'cli':
            return CLIUI(**config)
        elif ui_type == 'gui':
            return GUIUI(**config)
        else:
            raise ValueError(f"Unknown UI type: {ui_type}")
