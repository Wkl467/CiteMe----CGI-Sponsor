from typing import Dict, List
import os
import requests
from groq import Groq

"""
Hybrid scoring: LLM provides verdict, score and reasoning, system calculates truth score.
Evidence from Tavily acts as proof supporting/contradicting the claim.
Uses local Ollama or Groq for LLM inference.
"""

# Initialize Groq client (optional - for team testing)
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if GROQ_API_KEY:
    client = Groq(api_key=GROQ_API_KEY)

def groq_analyze(prompt: str, system_message: str) -> str:
    """Call Groq API for LLM analysis (for team testing)"""
    if not GROQ_API_KEY:
        raise ValueError("GROQ_API_KEY environment variable is not set. Get a free key at: https://console.groq.com/keys")
    
    response = client.chat.completions.create(
        messages=[
            {"role": "system", "content": system_message},
            {"role": "user", "content": prompt}
        ],
        model="llama-3.3-70b-versatile",
        temperature=0.1,
        max_tokens=300
    )
    
    return response.choices[0].message.content


def local_analyze(prompt: str, system_message: str) -> str:
    """Call local Ollama for LLM analysis"""
    try:
        response = requests.post(
            "http://localhost:11434/api/chat",
            json={
                "model": "llama3.1:8b",
                "messages": [
                    {"role": "system", "content": system_message},
                    {"role": "user", "content": prompt}
                ],
                "stream": False,
                "options": {"temperature": 0.1}
            },
            timeout=60
        )
        response.raise_for_status()
        return response.json()["message"]["content"]
    except Exception as e:
        raise Exception(f"Ollama API error: {str(e)}. Make sure Ollama is running with 'ollama serve' and llama3.1:8b model is available.")


# LLM determines verdict and reasoning, system calculates confidence score.
def check_claim(claim: str, references: List[Dict[str, str]]) -> Dict[str, any]:
    if not references:
        return {
            "truth_score": 0.00,
            "verdict": "No Evidence",
            "reasoning": "No evidence was provided for fact-checking."
        }
    
    # Build evidence context from Tavily results (limit snippet length)
    evidence_text = "\n\n".join([
        f"Evidence {i+1} ({ref.get('title', 'Source')}): {ref['snippet'][:400]}"
        for i, ref in enumerate(references[:5])  # Max 5 pieces of evidence
    ])
    
    # Enhanced prompt - ask LLM to provide truth score that measures claim truthfulness
    prompt = f"""Analyze this statement and rate HOW TRUE the statement itself is based on the evidence.

                STATEMENT: {claim}

                SOURCES:
                {evidence_text}

                Your job: Rate how TRUE or FALSE the statement is on a scale from 0.00 to 1.00.

                TRUTH_SCORE scale:
                - 0.90-1.00 = Statement is definitely TRUE (strong evidence supports it)
                - 0.70-0.89 = Statement is mostly TRUE (good evidence supports it)
                - 0.51-0.69 = Statement is somewhat TRUE (weak/mixed evidence leans toward true)
                - 0.50 = Uncertain (evidence is balanced or insufficient)
                - 0.31-0.49 = Statement is somewhat FALSE (weak/mixed evidence leans toward false)
                - 0.10-0.30 = Statement is mostly FALSE (good evidence contradicts it)
                - 0.00-0.09 = Statement is definitely FALSE (strong evidence contradicts it)

                Respond ONLY in this format:
                VERDICT: [True/False/Uncertain]
                TRUTH_SCORE: [0.00 to 1.00 - rate how true the STATEMENT is]
                REASONING: [Brief explanation of why the claim is true/false/uncertain based on reasoning. Do not reference the evidence.]
                """
    
    try:
        # Use local LLM by default, Groq available for team testing
        if GROQ_API_KEY:
            result_text = groq_analyze(prompt, "You are a fact-checking assistant. Analyze evidence objectively and provide clear verdicts.")
        else:
            result_text = local_analyze(prompt, "You are a fact-checking assistant. Analyze evidence objectively and provide clear verdicts.")
        
        # Parse the LLM response
        verdict = "Uncertain"
        truth_score = 0.50
        reasoning = ""
        
        for line in result_text.split('\n'):
            line = line.strip()
            if line.startswith("VERDICT:"):
                verdict = line.split(":", 1)[1].strip()
            elif line.startswith("TRUTH_SCORE:"):
                # Extract truth score from LLM response
                score_text = line.split(":", 1)[1].strip()
                truth_score = float(score_text)
                truth_score = max(0.0, min(1.0, truth_score))
            elif line.startswith("REASONING:"):
                reasoning = line.split(":", 1)[1].strip()
        
        return {
            "truth_score": truth_score,
            "verdict": verdict,
            "reasoning": reasoning
        }
        
    except Exception as e:
        return {
            "truth_score": 0.00,
            "verdict": "Error",
            "reasoning": f"An error occurred: {str(e)}"
        }
