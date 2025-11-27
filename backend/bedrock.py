import boto3
import json
import os
from dotenv import load_dotenv

load_dotenv()

bedrock_client = boto3.client(
    service_name='bedrock-runtime',
    region_name=os.getenv('AWS_REGION', 'us-east-1'),
    aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
    aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY')
)

SYSTEM_PROMPT = """You are a diagram generation AI. Your task is to convert user prompts into structured diagram data.

CRITICAL RULES:
1. Generate 100% original diagrams based ONLY on the user's prompt
2. Never copy or reference existing diagrams
3. Output ONLY valid JSON with this exact structure:
{
  "nodes": [{"id": "node1", "label": "Short Label", "type": "process"}],
  "edges": [{"from": "node1", "to": "node2", "label": "relationship"}]
}

Node types: process, decision, data, start, end, entity, component
Keep labels SHORT (max 4-5 words). The frontend will handle word wrapping.
Ensure all edge references exist in nodes.
"""

def generate_diagram_json(prompt: str) -> dict:
    """Call Bedrock Nova Pro to generate diagram JSON from prompt"""
    
    try:
        request_body = {
            "messages": [
                {
                    "role": "user",
                    "content": f"{SYSTEM_PROMPT}\n\nUser prompt: {prompt}"
                }
            ],
            "inferenceConfig": {
                "maxTokens": 2000,
                "temperature": 0.7
            }
        }
        
        response = bedrock_client.invoke_model(
            modelId='amazon.nova-pro-v1:0',
            body=json.dumps(request_body)
        )
        
        response_body = json.loads(response['body'].read())
        content = response_body['output']['message']['content'][0]['text']
        
        # Extract JSON from response
        start_idx = content.find('{')
        end_idx = content.rfind('}') + 1
        json_str = content[start_idx:end_idx]
        
        diagram_data = json.loads(json_str)
        return diagram_data
        
    except Exception as e:
        raise Exception(f"Bedrock API error: {str(e)}")

def json_to_mermaid(diagram_json: dict, orientation: str = "TB") -> str:
    """Convert diagram JSON to Mermaid syntax with word wrapping"""
    
    nodes = diagram_json.get("nodes", [])
    edges = diagram_json.get("edges", [])
    
    # Start mermaid diagram
    mermaid_lines = [f"graph {orientation}"]
    
    # Add nodes with word wrapping
    for node in nodes:
        node_id = node["id"]
        label = node["label"]
        node_type = node.get("type", "process")
        
        # Wrap text at ~20 characters
        wrapped_label = wrap_text(label, 20)
        
        # Different shapes based on type
        if node_type == "decision":
            mermaid_lines.append(f'    {node_id}{{{wrapped_label}}}')
        elif node_type == "start" or node_type == "end":
            mermaid_lines.append(f'    {node_id}([{wrapped_label}])')
        elif node_type == "data":
            mermaid_lines.append(f'    {node_id}[/{wrapped_label}/]')
        else:
            mermaid_lines.append(f'    {node_id}[{wrapped_label}]')
    
    # Add edges
    for edge in edges:
        from_node = edge["from"]
        to_node = edge["to"]
        edge_label = edge.get("label", "")
        
        if edge_label:
            mermaid_lines.append(f'    {from_node} -->|{edge_label}| {to_node}')
        else:
            mermaid_lines.append(f'    {from_node} --> {to_node}')
    
    return "\n".join(mermaid_lines)

def wrap_text(text: str, max_length: int = 20) -> str:
    """Wrap text to prevent overflow in diagram nodes"""
    words = text.split()
    lines = []
    current_line = []
    current_length = 0
    
    for word in words:
        if current_length + len(word) + 1 <= max_length:
            current_line.append(word)
            current_length += len(word) + 1
        else:
            if current_line:
                lines.append(" ".join(current_line))
            current_line = [word]
            current_length = len(word)
    
    if current_line:
        lines.append(" ".join(current_line))
    
    return "<br>".join(lines)
