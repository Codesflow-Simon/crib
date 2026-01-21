"""Factory for creating game agents."""

from typing import Dict, Any, Optional
from agents.agent import Agent
from agents.human_agent import HumanAgent
from agents.ai_agent import AIAgent


class AgentFactory:
    """Factory for creating agent instances."""
    
    @staticmethod
    def create_agent(agent_type: str, name: Optional[str] = None, config: Optional[Dict[str, Any]] = None) -> Agent:
        """
        Create an agent of the specified type.
        
        Args:
            agent_type: Type of agent ('human', 'ai', etc.)
            name: Optional name for the agent
            config: Optional configuration dictionary for the agent
        
        Returns:
            Agent instance
        """
        if config is None:
            config = {}
        
        agent_type = agent_type.lower()
        
        if agent_type == 'human':
            return HumanAgent(name or "Human")
        elif agent_type == 'ai':
            return AIAgent(name or "AI", **config)
        else:
            raise ValueError(f"Unknown agent type: {agent_type}")
