"""
Demo: Solving the Execution Agent Overload Problem

This demonstrates how the search funnel approach efficiently finds the right agent
among 25+ specialized execution agents without overwhelming the Interaction Agent.

The Problem:
- After days of use, you have 25+ specialized agents
- Passing all agents to the Interaction Agent every time is inefficient
- Need intelligent filtering to find relevant agents quickly

The Solution (Search Funnel):
1. Entity Match (O(1) lookup) - Catches ~60-70% of cases
2. Action Classification (embedding similarity) - Catches ~20%
3. LLM Reasoning (final selection among candidates)
"""

from agent_search_open_sesame import AgentSearch
from sample_agents_db import create_sample_agents, simulate_llm_call
from agent_embeddings import load_embeddings
from openai import OpenAI
import os
from dotenv import load_dotenv
import time

# Load environment
load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def llm_call(prompt: str) -> str:
    """Make an actual LLM call for agent selection."""
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a helpful assistant that selects the most appropriate agent for a task."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            max_tokens=100
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        print(f"Error calling LLM: {e}")
        return simulate_llm_call(prompt)


def demo_unified_search(searcher: AgentSearch, query: str):
    """
    Run a unified search demo using the select() method.
    Automatically handles both single and bulk queries.
    """
    print(f"\n{'='*80}")
    print(f"QUERY: '{query}'")
    print(f"{'='*80}")
    
    # Use unified select() - automatically determines single vs bulk
    selected = searcher.select(query, llm_call)
    
    if selected:
        if len(selected) == 1:
            print(f"\n🤖 Selected Agent:")
            print(f"   ✅ {selected[0].name} ({selected[0].id})")
        else:
            print(f"\n🤖 Selected {len(selected)} Agents:")
            for agent in selected:
                print(f"   ✅ {agent.name} ({agent.id})")
    else:
        print(f"\n❌ Suitable Agent Not Found")


def main():
    # Create agent database
    agents = create_sample_agents()
    
    # Load pre-computed embeddings
    precomputed_embeddings = load_embeddings()
    
    # Initialize search with pre-computed embeddings
    searcher = AgentSearch(
        agents=agents, 
        llm_call=llm_call,
        precomputed_embeddings=precomputed_embeddings
    )
    
    print(f"\nAgent Search Demo ({len(agents)} agents loaded)")
    print("Using unified select() method - auto-detects single vs bulk queries")
    print("="*80)
    
    # All test queries - unified handling
    test_queries = [
        # Single-agent queries
        "Email Alice about the marketing campaign",
        "Remind me to take my medication tonight",
        "Find good sushi restaurants in Tokyo",
        "When is my next client call?",
        "Debug this Python error in my code",
        "What's our Q3 budget looking like?",
        "Schedule a gym session tomorrow morning",
        "Review the latest pull request on GitHub",
        
        # Negative test cases - should return "Suitable Agent Not Found"
        "Play my favorite video game on Steam",
        "Send a fax to the legal department",
        
        # Bulk queries - auto-detected by expansion keywords
        "Email everyone about the company all-hands meeting",
        "Send an email to everyone except Alice about the project update",
        "Post to all my social media accounts about the product launch", # Negative test case since no social media agents exist
    ]
    
    for query in test_queries:
        demo_unified_search(searcher, query)
        time.sleep(0.5)


if __name__ == "__main__":
    main()
