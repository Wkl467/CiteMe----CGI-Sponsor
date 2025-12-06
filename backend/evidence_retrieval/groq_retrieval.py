from typing import List, Dict
from groq import Groq
import os

# Get API key from environment variable for security
api_key = os.getenv("GROQ_API_KEY", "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")
client = Groq(api_key=api_key)
async def retrieve_references(
    claims: List[str],
    settings=None,
) -> Dict[str, List[Dict[str, str]]]:
    results: Dict[str, List[Dict[str, str]]] = {}
    prompt_template = (
        "Answer with only 'True', 'False', or 'Undetermined'. "
        "Add a short one or two sentence explanation.\n"
        "Provide three reputable source URLs supporting the answer.\n\n"
        "Question: {claim}"
    )
    for claim in claims:
        try:
            response = client.chat.completions.create(
                messages=[
                    {
                        "role": "system",
                        "content": "You are a precise and objective scientific assistant.",
                    },
                    {
                        "role": "user",
                        "content": prompt_template.format(claim=claim),
                    },
                ],
                model="llama-3.3-70b-versatile",
                temperature=0.0,
                max_tokens=300,
            )
            answer = response.choices[0].message.content.strip()
            results[claim] = [
                {
                    "title": "groq_analysis",
                    "url": "groq://result",
                    "snippet": answer,
                }
            ]
        except Exception as e:
            results[claim] = [
                {
                    "title": "groq_error",
                    "url": "groq://error",
                    "snippet": str(e),
                }
            ]
    return results
