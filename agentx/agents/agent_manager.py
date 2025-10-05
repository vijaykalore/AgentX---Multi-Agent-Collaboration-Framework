from agentx.agents.contract_review_agent import ContractReviewAgent
from agentx.agents.case_analysis_agent import CaseAnalysisAgent
from agentx.agents.risk_analysis_agent import RiskAnalysisAgent
from agentx.memory.memory_store import MemoryStore
from typing import Dict, Any

class AgentManager:
    def __init__(self, memory_store: MemoryStore, openai_api_key: str):
        self.agents = {}
        self.memory_store = memory_store
        self.openai_api_key = openai_api_key
        self.register_default_agents()

    def register_default_agents(self):
        self.register_agent('contract_review', ContractReviewAgent)
        self.register_agent('case_analysis', CaseAnalysisAgent)
        self.register_agent('risk_analysis', RiskAnalysisAgent)

    def register_agent(self, name: str, agent_class):
        self.agents[name] = agent_class

    def get_agent(self, name: str):
        if name in self.agents:
            return self.agents[name](name, self.memory_store, self.openai_api_key)
        return None