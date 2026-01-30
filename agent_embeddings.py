"""
Pre-computed embeddings for agent types.
This module generates and stores embeddings to avoid redundant API calls.

NOTE: This file was generated with an LLM to populate embedding functionality.
"""

import json
import os
from pathlib import Path
from openai import OpenAI
from dotenv import load_dotenv

# Load environment
load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

EMBEDDINGS_FILE = Path(__file__).parent / "agent_type_embeddings.json"


def generate_embedding(text: str) -> list[float]:
    """Generate embedding for a single text using OpenAI API."""
    try:
        response = client.embeddings.create(
            model="text-embedding-3-small",
            input=text
        )
        return response.data[0].embedding
    except Exception as e:
        print(f"Error generating embedding for '{text}': {e}")
        return None


def generate_agent_type_embeddings(agent_types: list[str]) -> dict[str, list[float]]:
    """
    Generate embeddings for a list of unique agent types.
    
    Args:
        agent_types: List of unique agent type strings
        
    Returns:
        Dictionary mapping agent_type -> embedding vector
    """
    embeddings = {}
    
    print(f"Generating embeddings for {len(agent_types)} agent types...")
    for agent_type in sorted(set(agent_types)):
        print(f"  Generating embedding for '{agent_type}'...")
        embedding = generate_embedding(agent_type)
        if embedding:
            embeddings[agent_type] = embedding
    
    print(f"✅ Successfully generated {len(embeddings)} embeddings")
    return embeddings


def save_embeddings(embeddings: dict[str, list[float]], filepath: Path = EMBEDDINGS_FILE):
    """Save embeddings to a JSON file."""
    with open(filepath, 'w') as f:
        json.dump(embeddings, f, indent=2)
    print(f"💾 Saved embeddings to {filepath}")


def load_embeddings(filepath: Path = EMBEDDINGS_FILE) -> dict[str, list[float]]:
    """
    Load pre-computed embeddings from JSON file.
    
    Returns:
        Dictionary mapping agent_type -> embedding vector
    """
    if not filepath.exists():
        print(f"⚠️  No embeddings file found at {filepath}")
        return {}
    
    with open(filepath, 'r') as f:
        embeddings = json.load(f)
    
    print(f"📦 Loaded {len(embeddings)} pre-computed embeddings")
    return embeddings


def create_and_save_embeddings_from_agents(agents: list) -> dict[str, list[float]]:
    """
    Extract unique agent types from agents and generate embeddings.
    
    Args:
        agents: List of Agent objects
        
    Returns:
        Dictionary of agent_type -> embedding
    """
    # Extract unique agent types
    unique_types = set(agent.agent_type for agent in agents if agent.agent_type)
    
    print(f"\nFound {len(unique_types)} unique agent types:")
    for agent_type in sorted(unique_types):
        print(f"  - {agent_type}")
    
    # Generate embeddings
    embeddings = generate_agent_type_embeddings(list(unique_types))
    
    # Save to file
    save_embeddings(embeddings)
    
    return embeddings


if __name__ == "__main__":
    from sample_agents_db import create_sample_agents
    
    print("="*80)
    print(" Generating Agent Type Embeddings")
    print("="*80)
    
    # Create sample agents
    agents = create_sample_agents()
    
    # Generate and save embeddings
    embeddings = create_and_save_embeddings_from_agents(agents)
    
    # Display summary
    print(f"\n{'='*80}")
    print(" Summary")
    print("="*80)
    print(f"Total agents: {len(agents)}")
    print(f"Unique agent types: {len(embeddings)}")
    print(f"Embedding dimensions: {len(next(iter(embeddings.values())))}")
    print(f"\nAgent types with embeddings:")
    for agent_type in sorted(embeddings.keys()):
        count = sum(1 for a in agents if a.agent_type == agent_type)
        print(f"  {agent_type}: {count} agents")
