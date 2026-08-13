from abc import ABC,abstractmethod
import google.genai as genai
from django.conf import settings

class LLMAdapter(ABC):
    @abstractmethod
    def generate_explanation(self,question:str,context_chunks:list[dict])->str:
        """
        
        """
        pass
    
    


class GeminiAdapter(LLMAdapter):
    def __init__(self):
        self.client=genai.Client(api_key=settings.GEMINI_API_KEY)
        
    
    def generate_explanation(self, question, context_chunks):
        
        context_text = "\n\n".join([
        f"""
        FILE: {c['path']}
        LINES: {c['start_line']}-{c['end_line']}
        SYMBOL: {c['symbol_name']}

        CODE:
        ```text
        {c['code']}

        """
            for c in context_chunks
        ])
        
        
        prompt = f"""You are CodeLens, a codebase intelligence assistant.

Answer the user's question using ONLY the provided code context.

Explanations must be structured, concise, and highly readable.
Do NOT repeat the same information.
Do NOT write huge paragraphs.
Use clean Markdown formatting, such as:
- Headings (`###`) to divide logical sections or topics
- Bullet lists or numbered lists
- Bold text for emphasis
- Inline code (`code`) and code blocks (` ```language ... ``` `) for code snippets

Citations Rules:
- At the end of each logical explanation section or paragraph, cite the source files and line ranges that support your explanation.
- For a single source, use the format: `**Source:** <file_path>:<start_line>-<end_line>`
- For multiple sources, list them as:
  `**Sources:**`
  `- <file_path>:<start_line>-<end_line>`
  `- <file_path2>:<start_line2>-<end_line2>`
- Do NOT mix citation numbers (like [1]) or citation links directly inside the text of your paragraphs. Keep all source references explicitly at the end of their respective paragraphs or sections under the "**Source:**" or "**Sources:**" lines.
- Always use the exact file path and line numbers provided in the context.

Code context:
{context_text}

User question:
{question}

Answer:"""
        
        response=self.client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt
        )
        
        return response.text
    

def get_llm_adapter()->LLMAdapter:
    return GeminiAdapter()