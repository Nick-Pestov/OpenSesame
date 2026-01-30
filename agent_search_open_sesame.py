# Each agent has the following structure
# Search funnel: Entity match → Type classification → LLM reasoning

from dataclasses import dataclass, field
from typing import Optional
from concurrent.futures import ThreadPoolExecutor, as_completed
from collections import defaultdict
import re
import time
import os
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables
load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


@dataclass(frozen=True)
class Agent:
    """Execution agent with searchable metadata."""
    id: str
    name: str
    summary: str # every x requests, summarize its purpose and keep it compressed ~ 200 words
    entities: tuple[str, ...] = field(default_factory=tuple)  # Changed to tuple for hashability
    # e.g., ("alice", "project-x") 
    # // whenever a key new noun/entity presents itself in a user request, 
    # create a functionality in the LLM response to add it to the agent's entities list 
    # e.g. "Please find Anthony in my contacts and email him about Project X --> Response: entities: ['anthony', 'project x'], "Sounds good Nick, just drafted up a response to Anthony A. regarding Project X. Should I send it now?"
    agent_type: str = ""  # e.g., "email", "reminder", "search" // used for rule-based classification
    last_used: float = 0.0  # timestamp for recency - changed default to avoid time.time() in frozen dataclass


class AgentSearch:
    """
    Lightweight agent search using a funnel approach:
    1. Entity match (deterministic, instant) 
    2. Action classification (embedding-based)
    3. LLM reasoning (on final candidates) 

    Class is responsible for maintaining indices for fast lookups.
    """
    
    def __init__(self, agents: list[Agent] = None, llm_call=None, embed_fn=None, precomputed_embeddings: dict[str, list[float]] = None, actions: set[str] = None):
        self.agents = agents or []
        self.llm_call = llm_call  # LLM function for action classification
        self.embed_fn = embed_fn or self._default_embed  # Embedding function
        
        # Optimized indices for O(1) lookups
        self.entity_index = defaultdict(list)  # entity -> [agents]
        self.action_index = defaultdict(list)  # action -> [agents]
        self.action_embeddings = {}  # action -> embedding vector
        
        # Actions are assumed to be extracted and categorized elsewhere (e.g., from agent database)
        # If precomputed_embeddings provided, actions will be derived from those keys
        self.actions = actions or set()
        
        # Load pre-computed embeddings if provided
        if precomputed_embeddings:
            self.action_embeddings.update(precomputed_embeddings)
            self.actions.update(precomputed_embeddings.keys())
        
        self._rebuild_indices()
    
    def _default_embed(self, text: str) -> list[float]:
        """Get embeddings using OpenAI's embedding API."""
        try:
            response = client.embeddings.create(
                model="text-embedding-3-small",
                input=text
            )
            return response.data[0].embedding
        except Exception as e:
            print(f"Error getting embedding: {e}")
            return [0.0] * 1536  # Return zero vector on failure
    
    def _rebuild_indices(self): # This should be done asynchronously or when nothing important is happening
        """Build optimized lookup indices for fast searching."""
        self.entity_index.clear()
        self.action_index.clear()
        
        # Only generate embeddings for actions that don't already have them
        for action in self.actions:
            if action not in self.action_embeddings:
                self.action_embeddings[action] = self.embed_fn(action)
        
        for agent in self.agents:
            for entity in agent.entities:
                self.entity_index[entity.lower()].append(agent)
            if agent.agent_type:
                if agent.agent_type not in self.actions:
                    self.actions.add(agent.agent_type)
                    # Only generate embedding if not pre-computed
                    if agent.agent_type not in self.action_embeddings:
                        self.action_embeddings[agent.agent_type] = self.embed_fn(agent.agent_type)
                self.action_index[agent.agent_type].append(agent)
    
    def _has_expansion_keywords(self, query: str) -> bool:
        """Detect if query implies bulk/expansion operations."""
        expansion_words = [
            'all', 'everyone', 'everybody', 'every', 'each',
            'except', 'excluding', 'but not', 'without', 
            'multiple', 'various', 'several', 'many', 'group', 'team', 'bulk', 'mass', 'broadcast'
        ]
        query_lower = query.lower()
        return any(word in query_lower for word in expansion_words)
    
    def search(self, query: str, max_candidates: int = 10) -> list[tuple[Agent, int]]:
        """
        Search for relevant agents using parallel funnel approach.
        Returns candidate agents with scores (higher = matched in more search methods).
        
        Args:
            query: User's search query
            max_candidates: Maximum number of candidates to return
        """
        query_lower = query.lower() # normalize for matching
        
        # Run both search methods in parallel
        with ThreadPoolExecutor(max_workers=2) as executor:
            futures = {
                executor.submit(self._match_entities, query_lower): 'entity',
                executor.submit(self._match_action, query_lower): 'action'
            }
            
            # Collect results as they complete
            agent_scores = defaultdict(int)  # agent -> count of methods that found it
            
            for future in as_completed(futures):
                matches = future.result()
                for agent in matches:
                    agent_scores[agent] += 1
        
        # Sort by: 1) score (how many methods found it), 2) recency
        sorted_candidates = sorted(
            agent_scores.items(),
            key=lambda x: (x[1], x[0].last_used),
            reverse=True
        )
        
        return sorted_candidates[:max_candidates]
    
    def _match_entities(self, query: str) -> list[Agent]:
        """
        Deterministic entity matching using indexed lookup. O(n*m) where n=entities, m=query words.
        'Alice' → Alice agent. No ambiguity, no embedding model required.
        """
        matches = set()
        # Check each indexed entity against query
        for entity, agents in self.entity_index.items():
            if entity in query:
                matches.update(agents)
        return list(matches)
    
    def _match_action(self, query: str) -> list[Agent]:
        """
        Embedding-based action classification. Finds the best matching action
        via semantic similarity, then returns all agents for that action.
        """
        if not self.action_embeddings:
            return []
        
        # Get query embedding
        query_embedding = self.embed_fn(query)
        
        # Find best matching action using cosine similarity
        best_action = None
        best_similarity = -1
        
        for action, action_embedding in self.action_embeddings.items():
            similarity = self._cosine_similarity(query_embedding, action_embedding)
            if similarity > best_similarity:
                best_similarity = similarity
                best_action = action
        
        # Return all agents for the best matching action
        if best_action and best_similarity > 0.3:  # Threshold to avoid bad matches
            return list(self.action_index.get(best_action, []))
        
        return []
    
    def _cosine_similarity(self, vec1: list[float], vec2: list[float]) -> float:
        """Calculate cosine similarity between two vectors."""
        if len(vec1) != len(vec2):
            return 0.0
        
        dot_product = sum(a * b for a, b in zip(vec1, vec2))
        mag1 = sum(a * a for a in vec1) ** 0.5
        mag2 = sum(b * b for b in vec2) ** 0.5
        
        if mag1 == 0 or mag2 == 0:
            return 0.0
        
        return dot_product / (mag1 * mag2)
    
    def select(
        self, 
        query: str, 
        llm_call,
        max_candidates: int = 10,
        expanded_max: int = 50,
        batch_size: int = 10,
        max_parallel: int = 4
    ) -> list[Agent]:
        """
        Unified search and selection method. Automatically determines whether to
        select a single agent or multiple agents based on query keywords.
        
        Args:
            query: User's search query
            llm_call: Function that takes a prompt and returns LLM response
            max_candidates: Default limit for normal queries
            expanded_max: Expanded limit for bulk queries
            batch_size: Number of candidates per LLM call (for bulk)
            max_parallel: Maximum concurrent LLM calls (for bulk)
        
        Returns:
            List of selected agents (single item for normal queries, multiple for bulk)
        """
        is_bulk = self._has_expansion_keywords(query)
        
        # Search with appropriate limits based on query type
        limit = expanded_max if is_bulk else max_candidates
        candidates = self.search(query, limit)
        
        if not candidates:
            return []
        
        agent_list = [agent for agent, _ in candidates]
        
        if is_bulk:
            # Multi-agent selection with batching
            return select_agents_with_llm(
                query, agent_list, llm_call, batch_size, max_parallel
            )
        else:
            # Single agent selection
            selected = select_agent_with_llm(query, agent_list, llm_call)
            return [selected] if selected else []


def select_agent_with_llm(query: str, candidates: list[Agent], llm_call) -> Optional[Agent]:
    """
    Final LLM reasoning step. Unlike semantic search which says
    "these words are similar", the LLM reasons about user intent.
    
    Example: "Cancel my lunch with Alice"
    - Semantic search might pick "Lunch Reminder Agent" (word similarity)
    - LLM understands this requires emailing Alice, picks "Email to Alice"
    
    Args:
        query: User's original request
        candidates: Agents from search funnel
        llm_call: Function that takes a prompt and returns LLM response
    
    Returns:
        Selected agent or None if no suitable agent found
    """
    if not candidates:
        return None
    
    if len(candidates) == 1:
        # Even with one candidate, verify it's actually suitable
        agent_descriptions = f"- {candidates[0].id}: {candidates[0].name} - {candidates[0].summary}"
        
        prompt = f"""Given the user's request, can this agent handle the task?

User request: "{query}"

Available agent:
{agent_descriptions}

Respond with ONLY the agent ID if suitable, or "NONE" if this agent cannot properly handle the request."""

        response = llm_call(prompt)
        
        if "NONE" in response.upper() or candidates[0].id not in response:
            return None
        return candidates[0]
    
    # Build prompt for LLM to reason about which agent(s) to use
    agent_descriptions = "\n".join(
        f"- {a.id}: {a.name} - {a.summary}" for a in candidates
    )
    
    prompt = f"""Given the user's request, which agent should handle this task?

User request: "{query}"

Available agents:
{agent_descriptions}

Respond with ONLY the agent ID if a suitable agent exists, or "NONE" if none of these agents can properly handle the request."""

    # Call LLM and parse response
    response = llm_call(prompt)
    
    # Check for explicit rejection
    if "NONE" in response.upper():
        return None
    
    # Find matching agent
    for agent in candidates:
        if agent.id in response:
            return agent
    
    return None  # No suitable agent found


def select_agents_with_llm(
    query: str, 
    candidates: list[Agent], 
    llm_call,
    batch_size: int = 10,
    max_parallel: int = 4
) -> list[Agent]:
    """
    Multi-agent selection for bulk queries (e.g., "email everyone except Alice").
    Processes candidates in parallel batches for efficiency.
    
    Args:
        query: User's original request
        candidates: Agents from search funnel (potentially large list)
        llm_call: Function that takes a prompt and returns LLM response
        batch_size: Number of candidates per LLM call
        max_parallel: Maximum concurrent LLM calls
    
    Returns:
        List of selected agents (can be empty if none suitable)
    """
    if not candidates:
        return []
    
    # Split candidates into batches
    batches = [
        candidates[i:i + batch_size] 
        for i in range(0, len(candidates), batch_size)
    ]
    
    def process_batch(batch: list[Agent]) -> list[Agent]:
        """Process a single batch and return matching agents."""
        agent_descriptions = "\n".join(
            f"- {a.id}: {a.name} - {a.summary}" for a in batch
        )
        
        prompt = f"""Given the user's request, which agents should handle this task?
The user may want MULTIPLE agents (e.g., "email everyone" means select all email agents that match).

User request: "{query}"

Available agents:
{agent_descriptions}

Respond with a comma-separated list of agent IDs that should handle this request.
If NONE of these agents are suitable, respond with "NONE".
Respect any exclusions in the request (e.g., "except Alice" means don't include Alice's agent)."""

        response = llm_call(prompt)
        
        if "NONE" in response.upper():
            return []
        
        # Find all matching agents from response
        selected = []
        for agent in batch:
            if agent.id in response:
                selected.append(agent)
        
        return selected
    
    # Process batches in parallel
    selected_agents = []
    
    with ThreadPoolExecutor(max_workers=max_parallel) as executor:
        futures = [executor.submit(process_batch, batch) for batch in batches]
        
        for future in as_completed(futures):
            selected_agents.extend(future.result())
    
    return selected_agents