import os
import json
from typing import Dict, Any 
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

class LLMEngine:
    def __init__(self):
        self.api_key = os.getenv("GROQ_API_KEY")
        self.model = os.getenv("LLM_MODEL", "llama-3.1-8b-instant")
        self.client = OpenAI(
            base_url="https://api.groq.com/openai/v1",
            api_key=self.api_key
        )

    def generate_summary(self, repo_data: Dict[str, Any]) -> str:
        if not self.api_key:
            return "Error: GROQ_API_KEY missing in .env file."
        stats = repo_data.get("overall_stats", {})
        hotspots = repo_data.get("complexity_hotspots", [])
        prompt = f"""
        Analyze this Python repository data:
        - Total Files: {stats.get('total_files')}
        - LOC: {stats.get('total_lines_of_code')}
        - Tech Stack: {json.dumps(stats.get('top_dependencies'))}
        - Complexity Hotspots: {json.dumps(hotspots[:3])}

        Provide a professional software architect's summary:
        1. **Project Overview**
        2. **Architecture Analysis**
        3. **Improvement Suggestions**
        """
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}]
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Groq Error: {str(e)}"

def get_ai_summary(repo_analysis: Dict[str, Any], provider: str = "groq") -> str:
    engine = LLMEngine()
    return engine.generate_summary(repo_analysis)