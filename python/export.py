"""
Export service for converting meeting notes to Markdown and PDF
"""
import logging
from pathlib import Path
from datetime import datetime
try:
    from weasyprint import HTML
    WEASYPRINT_AVAILABLE = True
except ImportError:
    WEASYPRINT_AVAILABLE = False
    logging.warning("WeasyPrint not available, PDF export will be limited")

logger = logging.getLogger(__name__)

class ExportService:
    def __init__(self, export_dir="data/exports"):
        self.export_dir = Path(export_dir)
        self.export_dir.mkdir(parents=True, exist_ok=True)
    
    def export_markdown(self, meeting):
        """Export meeting notes as Markdown"""
        filename = f"{meeting['title']}_{meeting['date']}.md".replace(' ', '_')
        filepath = self.export_dir / filename
        
        notes = meeting.get('notes', {})
        
        # Build Markdown content
        content = []
        content.append(f"# {meeting['title']}\n")
        content.append(f"**Date:** {meeting['date']}\n")
        content.append(f"**Time:** {meeting.get('start_time', 'N/A')} - {meeting.get('end_time', 'N/A')}\n")
        content.append("\n---\n\n")
        
        # Detailed Notes
        content.append("## Detailed Notes\n\n")
        content.append(notes.get('detailed_notes', 'No detailed notes available.'))
        content.append("\n\n")
        
        # Key Points
        content.append("## Key Points\n\n")
        key_points = notes.get('key_points', [])
        if key_points:
            for point in key_points:
                content.append(f"- {point}\n")
        else:
            content.append("No key points extracted.\n")
        content.append("\n")
        
        # Decisions
        content.append("## Decisions\n\n")
        decisions = notes.get('decisions', [])
        if decisions:
            for decision in decisions:
                content.append(f"- {decision}\n")
        else:
            content.append("No decisions recorded.\n")
        content.append("\n")
        
        # Action Items
        content.append("## Action Items\n\n")
        action_items = notes.get('action_items', [])
        if action_items:
            for item in action_items:
                task = item.get('task', 'N/A')
                owner = item.get('owner', '')
                due_date = item.get('due_date', '')
                
                line = f"- [ ] {task}"
                if owner:
                    line += f" (Owner: {owner})"
                if due_date:
                    line += f" - Due: {due_date}"
                content.append(line + "\n")
        else:
            content.append("No action items identified.\n")
        content.append("\n")
        
        # Full Transcript
        content.append("---\n\n")
        content.append("## Full Transcript\n\n")
        content.append("```\n")
        content.append(meeting.get('transcript', 'No transcript available.'))
        content.append("\n```\n")
        
        # Write to file
        with open(filepath, 'w', encoding='utf-8') as f:
            f.writelines(content)
        
        logger.info(f"Exported Markdown: {filepath}")
        return str(filepath)
    
    def export_pdf(self, meeting):
        """Export meeting notes as PDF"""
        if not WEASYPRINT_AVAILABLE:
            # Fallback: just export Markdown
            logger.warning("PDF export not available, exporting Markdown instead")
            return self.export_markdown(meeting)
        
        filename = f"{meeting['title']}_{meeting['date']}.pdf".replace(' ', '_')
        filepath = self.export_dir / filename
        
        # Generate HTML content
        html_content = self._generate_html(meeting)
        
        # Convert to PDF
        HTML(string=html_content).write_pdf(filepath)
        
        logger.info(f"Exported PDF: {filepath}")
        return str(filepath)
    
    def _generate_html(self, meeting):
        """Generate HTML content for PDF export"""
        notes = meeting.get('notes', {})
        
        html = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <style>
        body {{
            font-family: Arial, sans-serif;
            line-height: 1.6;
            max-width: 800px;
            margin: 40px auto;
            padding: 20px;
        }}
        h1 {{
            color: #1976d2;
            border-bottom: 3px solid #1976d2;
            padding-bottom: 10px;
        }}
        h2 {{
            color: #333;
            margin-top: 30px;
            border-bottom: 1px solid #ddd;
            padding-bottom: 5px;
        }}
        .metadata {{
            background: #f5f5f5;
            padding: 15px;
            border-radius: 5px;
            margin: 20px 0;
        }}
        ul {{
            padding-left: 25px;
        }}
        li {{
            margin: 10px 0;
        }}
        .transcript {{
            background: #f9f9f9;
            padding: 15px;
            border-left: 3px solid #1976d2;
            white-space: pre-wrap;
            font-family: monospace;
            font-size: 12px;
        }}
    </style>
</head>
<body>
    <h1>{meeting['title']}</h1>
    
    <div class="metadata">
        <strong>Date:</strong> {meeting['date']}<br>
        <strong>Time:</strong> {meeting.get('start_time', 'N/A')} - {meeting.get('end_time', 'N/A')}
    </div>
    
    <h2>Detailed Notes</h2>
    <p>{notes.get('detailed_notes', 'No detailed notes available.')}</p>
    
    <h2>Key Points</h2>
    <ul>
"""
        
        key_points = notes.get('key_points', [])
        if key_points:
            for point in key_points:
                html += f"        <li>{point}</li>\n"
        else:
            html += "        <li>No key points extracted.</li>\n"
        
        html += "    </ul>\n\n"
        html += "    <h2>Decisions</h2>\n    <ul>\n"
        
        decisions = notes.get('decisions', [])
        if decisions:
            for decision in decisions:
                html += f"        <li>{decision}</li>\n"
        else:
            html += "        <li>No decisions recorded.</li>\n"
        
        html += "    </ul>\n\n"
        html += "    <h2>Action Items</h2>\n    <ul>\n"
        
        action_items = notes.get('action_items', [])
        if action_items:
            for item in action_items:
                task = item.get('task', 'N/A')
                owner = item.get('owner', '')
                due_date = item.get('due_date', '')
                
                line = f"☐ {task}"
                if owner:
                    line += f" (Owner: {owner})"
                if due_date:
                    line += f" - Due: {due_date}"
                html += f"        <li>{line}</li>\n"
        else:
            html += "        <li>No action items identified.</li>\n"
        
        html += """    </ul>
    
    <h2>Full Transcript</h2>
    <div class="transcript">"""
        html += meeting.get('transcript', 'No transcript available.')
        html += """</div>
</body>
</html>
"""
        
        return html
