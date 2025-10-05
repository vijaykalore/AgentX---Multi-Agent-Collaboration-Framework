from agentx.agents.base_agent import LegalAgent
from typing import Dict, Any

class CaseAnalysisAgent(LegalAgent):
    def process_input(self, input_data: Dict[str, Any], conversation_id: str) -> Dict[str, Any]:
        query = input_data.get('query', '')
        memory = self.get_memory(conversation_id)
        prompt = f"Based on previous context: {memory}\nAnalyze the following legal case: {query}"
        try:
            response = self.llm.invoke(prompt).content
            result = {"analysis": response}
            self.save_memory(conversation_id, {"input": query, "output": response})
            return result
        except Exception as e:
            return {"error": str(e)}