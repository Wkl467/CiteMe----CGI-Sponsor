from typing import List, Dict
from groq import Groq

client = Groq(api_key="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")

async def retrieve_references(claims: List[str], settings=None) -> Dict[str, List[Dict[str, str]]]:
    results = {}

    for claim in claims:
        try:
            response = client.chat.completions.create(
                messages=[
                    {"role": "system", "content": "You are a precise and objective scientific assistant."},
                    {"role": "user", "content":
                        f"Answer with only 'True', 'False', or 'Undetermined'. "
                        f"Add a short one or two sentence explanation.\n"
                        f"Then provide three reputable source URLs supporting your answer.\n\n"
                        f"Question: {claim}"
                    }
                ],
                model="llama-3.3-70b-versatile"
            )

            answer = response.choices[0].message.content

            results[claim] = [{
                "title": "groq_analysis",
                "url": "groq://result",
                "snippet": answer
            }]

        except Exception as e:
            results[claim] = [{
                "title": "groq_error",
                "url": "groq://error",
                "snippet": str(e)
            }]

    return results




