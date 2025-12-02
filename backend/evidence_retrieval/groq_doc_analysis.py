from groq import Groq
from typing import Literal


class DocumentAnalyzer:
    def __init__(self, api_key: str):
        self.client = Groq(api_key=api_key)

    def analyze_document(self, document_content: str, claim: str) -> dict:
        prompt = (
            f"Based on the following document, answer with only 'True', 'False', or 'Undetermined'. "
            f"Add a short one or two sentence explanation.\n\n"
            f"Document:\n{document_content}\n\n"
            f"Claim to verify: {claim}"
        )

        try:
            response = self.client.chat.completions.create(
                messages=[
                    {"role": "system", "content": "You are a precise and objective scientific assistant."},
                    {"role": "user", "content": prompt},
                ],
                model="llama-3.3-70b-versatile",
                temperature=0.0,
                max_tokens=150,
            )

            answer = response.choices[0].message.content.strip()

            verdict = answer.split()[0] if answer.split() else "Undetermined"

            return {
                "verdict": verdict,
                "full_response": answer,
                "status": "success"
            }

        except Exception as e:
            return {
                "verdict": "Error",
                "full_response": str(e),
                "status": "error"
            }

