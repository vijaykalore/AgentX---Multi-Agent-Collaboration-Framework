from agentx.agents.base_agent import LegalAgent
from typing import Dict, Any

class RiskAnalysisAgent(LegalAgent):
    def process_input(self, input_data: Dict[str, Any], conversation_id: str) -> Dict[str, Any]:
        query = input_data.get('query', '')
        memory = self.get_memory(conversation_id)
        prompt = f"Based on previous context: {memory}\nAssess risks in the following legal scenario: {query}"
        try:
            response = self.llm.invoke(prompt).content
            result = {"risk_assessment": response}
            self.save_memory(conversation_id, {"input": query, "output": response})
            return result
        except Exception as e:
            return {"error": str(e)}