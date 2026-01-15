import os
import groq
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

class GroqService:
    def __init__(self):
        # Allow starting without key for admin/testing purposes
        if not GROQ_API_KEY or GROQ_API_KEY.startswith("gsk_change"):
            print("Warning: GROQ_API_KEY is missing or default. Chat features will fail.")
            self.client = None
        else:
            try:
                self.client = groq.Groq(api_key=GROQ_API_KEY)
            except Exception as e:
                print(f"Error initializing Groq client: {e}")
                self.client = None
        
        # Pricing estimation (per 1k tokens) - Example rates
        # Adjust based on actual model used.
        self.pricing = {
            "llama-3.3-70b-versatile": {"input": 0.00059, "output": 0.00079},
            "llama3-8b-8192": {"input": 0.00005, "output": 0.00010},
            "mixtral-8x7b-32768": {"input": 0.00027, "output": 0.00027},
            "gemma-7b-it": {"input": 0.00010, "output": 0.00010},
        }
        self.default_model = "llama-3.3-70b-versatile"

    def chat_completion(self, messages, model=None):
        if not self.client:
             return {"error": "Groq API Key missing or invalid."}

        model = model or self.default_model
        try:
            completion = self.client.chat.completions.create(
                messages=messages,
                model=model,
            )
            response_content = completion.choices[0].message.content
            usage = completion.usage
            
            # Calculate cost
            cost = 0.0
            if usage:
                prompt_tokens = usage.prompt_tokens
                completion_tokens = usage.completion_tokens
                
                rates = self.pricing.get(model, self.pricing["llama-3.3-70b-versatile"]) # Fallback
                input_cost = (prompt_tokens / 1000) * rates["input"]
                output_cost = (completion_tokens / 1000) * rates["output"]
                cost = input_cost + output_cost

                return {
                    "content": response_content,
                    "prompt_tokens": prompt_tokens,
                    "completion_tokens": completion_tokens,
                    "total_tokens": usage.total_tokens,
                    "cost": cost,
                    "model": model
                }
            return {"content": response_content, "error": "No usage data"}

        except Exception as e:
            return {"error": str(e)}

groq_service = GroqService()
