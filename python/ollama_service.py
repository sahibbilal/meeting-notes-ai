"""
Ollama service for generating meeting notes using local LLM
"""
import logging
import json
import httpx

logger = logging.getLogger(__name__)

class OllamaService:
    def __init__(self, base_url="http://localhost:11434", model="llama3"):
        self.base_url = base_url
        self.model = model
        self.client = httpx.Client(timeout=120.0)
        
    def generate_notes(self, transcript):
        """Generate structured notes from transcript"""
        try:
            logger.info("Generating notes with Ollama")
            
            # Generate detailed notes
            detailed_notes = self._generate_detailed_notes(transcript)
            
            # Generate key points
            key_points = self._generate_key_points(transcript)
            
            # Extract decisions
            decisions = self._extract_decisions(transcript)
            
            # Extract action items
            action_items = self._extract_action_items(transcript)
            
            return {
                'detailed_notes': detailed_notes,
                'key_points': key_points,
                'decisions': decisions,
                'action_items': action_items
            }
        except Exception as e:
            logger.error(f"Error generating notes: {e}")
            raise
    
    def _generate_detailed_notes(self, transcript):
        """Generate detailed meeting notes"""
        prompt = f"""You are an expert meeting note-taker. Based on the following meeting transcript, write comprehensive and well-structured meeting notes.

Transcript:
{transcript}

Instructions:
- Create organized, detailed notes covering all main topics discussed
- Use clear headings and bullet points
- Maintain chronological flow where relevant
- Include important context and details

Detailed Notes:"""

        response = self._call_ollama(prompt)
        return response.strip()
    
    def _generate_key_points(self, transcript):
        """Extract key points from transcript"""
        prompt = f"""Based on the following meeting transcript, extract the most important key points in a bulleted list.

Transcript:
{transcript}

Instructions:
- List 3-7 most important key points
- Be concise but specific
- Focus on main topics and important information

Key Points (one per line, starting with -):"""

        response = self._call_ollama(prompt)
        
        # Parse into list
        lines = response.strip().split('\n')
        key_points = []
        for line in lines:
            line = line.strip()
            if line and (line.startswith('-') or line.startswith('•')):
                key_points.append(line.lstrip('-•').strip())
        
        return key_points
    
    def _extract_decisions(self, transcript):
        """Extract decisions made during meeting"""
        prompt = f"""Based on the following meeting transcript, extract all decisions that were made.

Transcript:
{transcript}

Instructions:
- List each decision clearly
- Only include confirmed decisions, not proposals or discussions
- Be specific about what was decided

Decisions (one per line, starting with -):"""

        response = self._call_ollama(prompt)
        
        # Parse into list
        lines = response.strip().split('\n')
        decisions = []
        for line in lines:
            line = line.strip()
            if line and (line.startswith('-') or line.startswith('•')):
                decisions.append(line.lstrip('-•').strip())
        
        return decisions
    
    def _extract_action_items(self, transcript):
        """Extract action items from transcript"""
        prompt = f"""Based on the following meeting transcript, extract all action items (tasks to be done).

Transcript:
{transcript}

Instructions:
- List each action item with task description
- Include owner name if mentioned
- Include due date if mentioned
- Format: {{task: "description", owner: "name", due_date: "date"}}

Action Items (one JSON object per line):"""

        response = self._call_ollama(prompt)
        
        # Parse action items
        action_items = []
        lines = response.strip().split('\n')
        
        for line in lines:
            line = line.strip()
            if line:
                # Try to parse as JSON first
                try:
                    if line.startswith('{'):
                        item = json.loads(line)
                        action_items.append(item)
                    else:
                        # Fallback: simple text parsing
                        if line.startswith('-') or line.startswith('•'):
                            line = line.lstrip('-•').strip()
                        action_items.append({'task': line})
                except json.JSONDecodeError:
                    # Simple text action item
                    if line.startswith('-') or line.startswith('•'):
                        line = line.lstrip('-•').strip()
                    if line:
                        action_items.append({'task': line})
        
        return action_items
    
    def _call_ollama(self, prompt):
        """Call Ollama API"""
        try:
            response = self.client.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False
                }
            )
            response.raise_for_status()
            result = response.json()
            return result.get('response', '')
        except Exception as e:
            logger.error(f"Error calling Ollama: {e}")
            raise
