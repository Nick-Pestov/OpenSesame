"""
Proactive Intelligence: Usage Pattern Detection & Agent Relationship Mapping

This module learns from user behavior to anticipate needs before they're expressed.
It tracks:
1. Temporal patterns - when agents are typically invoked (day/hour)
2. Agent relationships - which agents are often used together or in sequence
3. Suggestions - proactive prompts based on detected patterns

Future Ideas (require individual agent access):
- Pre-draft email responses when important emails arrive
- Auto-populate agent context based on calendar events
- Suggest agent creation based on repeated manual tasks
"""

from dataclasses import dataclass, field
from collections import defaultdict
from datetime import datetime
import math
from typing import Optional
import time


@dataclass
class AgentUsageEvent:
    """A single recorded usage of an agent."""
    agent_id: str
    agent_type: str
    timestamp: float
    query: str  # What query triggered this agent
    day_of_week: int  # 0=Monday, 6=Sunday
    hour_of_day: int  # 0-23


@dataclass
class TemporalPattern:
    """Detected pattern for when an agent is typically used."""
    agent_id: str
    peak_days: list[int]  # Days with above-average usage
    peak_hours: list[int]  # Hours with above-average usage
    confidence: float  # 0-1, based on sample size and consistency
    avg_uses_per_week: float
    last_suggestion_time: float = 0.0  # Avoid spamming suggestions


@dataclass  
class AgentRelationship:
    """Tracks sequential usage between two agents."""
    source_agent_id: str
    target_agent_id: str
    co_occurrence_count: int = 0  # Used in same session
    sequential_count: int = 0  # Target used within N minutes of source
    avg_gap_seconds: float = 0.0  # Average time between source and target


@dataclass
class ProactiveSuggestion:
    """A suggestion to show the user."""
    agent_id: str
    agent_name: str
    reason: str  # e.g., "You usually email Bob on Monday mornings"
    suggested_query: Optional[str] = None
    related_agents: list[str] = field(default_factory=list)
    confidence: float = 0.0


class UsagePatternTracker:
    """
    Tracks agent usage patterns and builds relationship maps.
    
    Learns:
    - When you typically use certain agents (day/hour patterns)
    - Which agents you use together (relationship mapping)
    - Generates proactive suggestions based on patterns
    """
    
    # Time window (seconds) to consider agents as "used together"
    SEQUENCE_WINDOW = 300  # 5 minutes
    SESSION_WINDOW = 1800  # 30 minutes for co-occurrence
    
    # Minimum events needed before making suggestions
    MIN_EVENTS_FOR_PATTERN = 3
    
    # Cooldown before suggesting same agent again
    SUGGESTION_COOLDOWN = 3600  # 1 hour
    
    def __init__(self):
        self.events: list[AgentUsageEvent] = []
        
        # Computed patterns (rebuilt from events)
        self.temporal_patterns: dict[str, TemporalPattern] = {}
        self.relationships: dict[tuple[str, str], AgentRelationship] = {}
        
        # Quick lookup indices
        self.events_by_agent: dict[str, list[AgentUsageEvent]] = defaultdict(list)
        self.agent_names: dict[str, str] = {}  # agent_id -> display name
    
    def record_usage(
        self, 
        agent_id: str, 
        agent_type: str, 
        query: str,
        agent_name: Optional[str] = None,
        timestamp: Optional[float] = None
    ):
        """
        Record an agent being used. Call this after every agent selection.
        
        Args:
            agent_id: Unique agent identifier
            agent_type: Agent category (email, calendar, etc.)
            query: The user query that triggered this agent
            agent_name: Human-readable name for suggestions
            timestamp: Override timestamp (for testing), defaults to now
        """
        ts = timestamp or time.time()
        dt = datetime.fromtimestamp(ts)
        
        event = AgentUsageEvent(
            agent_id=agent_id,
            agent_type=agent_type,
            timestamp=ts,
            query=query,
            day_of_week=dt.weekday(),
            hour_of_day=dt.hour
        )
        
        self.events.append(event)
        self.events_by_agent[agent_id].append(event)
        
        if agent_name:
            self.agent_names[agent_id] = agent_name
        
        # Update relationships with recent agents
        self._update_relationships(event)
        
        # Recompute patterns periodically (every 10 events)
        if len(self.events) % 10 == 0:
            self._compute_patterns()
    
    def _update_relationships(self, new_event: AgentUsageEvent):
        """Update relationship map based on recent agent usage."""
        recent_cutoff = new_event.timestamp - self.SESSION_WINDOW
        sequence_cutoff = new_event.timestamp - self.SEQUENCE_WINDOW
        
        for event in reversed(self.events[:-1]):  # Exclude the new event
            if event.timestamp < recent_cutoff: # too old
                break
            
            if event.agent_id == new_event.agent_id: # skip self
                continue
            
            # Create relationship key (ordered pair)
            key = (event.agent_id, new_event.agent_id)
            
            if key not in self.relationships:
                self.relationships[key] = AgentRelationship(
                    source_agent_id=event.agent_id,
                    target_agent_id=new_event.agent_id
                )
            
            rel = self.relationships[key]
            rel.co_occurrence_count += 1
            
            # Check if sequential (within tighter window in this case 5 minutes)
            if event.timestamp >= sequence_cutoff:
                gap = new_event.timestamp - event.timestamp
                # Update rolling average
                rel.avg_gap_seconds = (
                    (rel.avg_gap_seconds * rel.sequential_count + gap) / 
                    (rel.sequential_count + 1)
                )
                rel.sequential_count += 1
    
    def _compute_patterns(self):
        """Analyze events to detect temporal patterns for each agent."""
        self.temporal_patterns.clear()
        
        for agent_id, events in self.events_by_agent.items():
            if len(events) < self.MIN_EVENTS_FOR_PATTERN:
                continue
            
            # Count by day and hour
            day_counts = defaultdict(int) # day_counts = {0: 3, 1: 0, 2: 0, ...}  // 3 on Monday
            hour_counts = defaultdict(int) # hour_counts = {0: 5, 1: 0, 2: 0, ...}  // 5 at midnight
            
            for event in events:
                day_counts[event.day_of_week] += 1
                hour_counts[event.hour_of_day] += 1
            
            total_events = len(events)
            
            # Find peak days (above average)
            avg_per_day = total_events / 7
            peak_days = [d for d, c in day_counts.items() if c > avg_per_day * 1.5] # peak if 50% above avg
            
            # Find peak hours (above average, grouped into ranges)
            avg_per_hour = total_events / 24
            peak_hours = [h for h, c in hour_counts.items() if c > avg_per_hour * 1.5] # peak if 50% above avg
            
            # Calculate confidence based on consistency and sample size
            # Initially calculated with pattern strength simpler formula (so number of events that fall in at peak times), this uses more of a slightly more mathematical approach that's more logarithmic and smooths out better
            if peak_days or peak_hours:
                day_conc = sum(day_counts[d] for d in peak_days) / total_events
                hour_conc = sum(hour_counts[h] for h in peak_hours) / total_events
                concentration = 0.5 * (day_conc + hour_conc)
                sample_factor = 1 - math.exp(-total_events / 10)  # Max at 10 events
                confidence = concentration * sample_factor
            else:
                confidence = 0.0
            
            # Calculate average uses per week
            if len(events) >= 2:
                time_span_weeks = (events[-1].timestamp - events[0].timestamp) / (7 * 24 * 3600)
                avg_uses_per_week = total_events / max(time_span_weeks, 1)
            else:
                avg_uses_per_week = total_events
            
            self.temporal_patterns[agent_id] = TemporalPattern(
                agent_id=agent_id,
                peak_days=sorted(peak_days),
                peak_hours=sorted(peak_hours),
                confidence=confidence,
                avg_uses_per_week=avg_uses_per_week
            )
    
    def get_suggestions(self, current_time: Optional[float] = None) -> list[ProactiveSuggestion]:
        """
        Get proactive suggestions based on current time and patterns.
        
        Returns agents the user typically uses at this day/time.
        """
        now = current_time or time.time()
        dt = datetime.fromtimestamp(now)
        current_day = dt.weekday() # 0=Monday
        current_hour = dt.hour # 0-23
        
        suggestions = []
        
        for agent_id, pattern in self.temporal_patterns.items():
            # Skip if recently suggested
            if now - pattern.last_suggestion_time < self.SUGGESTION_COOLDOWN: # 1 hour
                continue
            
            # Check if current time matches pattern
            day_match = current_day in pattern.peak_days
            hour_match = current_hour in pattern.peak_hours or any(
                abs(current_hour - h) <= 1 for h in pattern.peak_hours
            )
            
            if day_match and hour_match and pattern.confidence > 0.3: # confidence threshold (arbirtrarily selected)
                # Find related agents
                related = self._get_related_agents(agent_id)
                
                # Build suggestion
                day_names = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
                peak_day_names = [day_names[d] for d in pattern.peak_days[:2]]
                
                reason = f"You typically use this on {', '.join(peak_day_names)}"
                if pattern.peak_hours:
                    hour_range = f"{min(pattern.peak_hours)}:00-{max(pattern.peak_hours)+1}:00"
                    reason += f" around {hour_range}"
                
                # Get a sample query from history
                recent_events = self.events_by_agent.get(agent_id, [])
                suggested_query = recent_events[-1].query if recent_events else None
                
                suggestions.append(ProactiveSuggestion(
                    agent_id=agent_id,
                    agent_name=self.agent_names.get(agent_id, agent_id),
                    reason=reason,
                    suggested_query=suggested_query,
                    related_agents=related,
                    confidence=pattern.confidence
                ))
                
                # Update last suggestion time
                pattern.last_suggestion_time = now
        
        # Sort by confidence
        suggestions.sort(key=lambda s: s.confidence, reverse=True)
        return suggestions[:3]  # Return top 3
    
    def _get_related_agents(self, agent_id: str, min_count: int = 2) -> list[str]:
        """Get agents frequently used with the given agent."""
        related = []
        
        for (source, target), rel in self.relationships.items():
            if source == agent_id and rel.co_occurrence_count >= min_count:
                related.append((target, rel.co_occurrence_count))
            elif target == agent_id and rel.co_occurrence_count >= min_count:
                related.append((source, rel.co_occurrence_count))
        
        # Sort by count, return just IDs
        related.sort(key=lambda x: x[1], reverse=True)
        return [agent_id for agent_id, _ in related[:3]]
    
    def get_relationship_map(self) -> dict:
        """
        Get the full relationship map for visualization/debugging.
        
        Returns dict with:
        - nodes: list of agent IDs
        - edges: list of {source, target, weight, avg_gap}
        """
        nodes = list(self.events_by_agent.keys())
        edges = []
        
        for (source, target), rel in self.relationships.items():
            if rel.co_occurrence_count >= 2:  # Filter weak relationships
                edges.append({
                    'source': source,
                    'source_name': self.agent_names.get(source, source),
                    'target': target,
                    'target_name': self.agent_names.get(target, target),
                    'co_occurrence': rel.co_occurrence_count,
                    'sequential': rel.sequential_count,
                    'avg_gap_seconds': round(rel.avg_gap_seconds, 1)
                })
        
        return {'nodes': nodes, 'edges': edges}
    
    def get_agent_stats(self, agent_id: str) -> dict:
        """Get detailed stats for a specific agent."""
        events = self.events_by_agent.get(agent_id, [])
        pattern = self.temporal_patterns.get(agent_id)
        
        if not events:
            return {'error': 'No usage data for this agent'}
        
        day_names = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
        day_counts = defaultdict(int)
        hour_counts = defaultdict(int)
        
        for event in events:
            day_counts[event.day_of_week] += 1
            hour_counts[event.hour_of_day] += 1
        
        return {
            'agent_id': agent_id,
            'agent_name': self.agent_names.get(agent_id, agent_id),
            'total_uses': len(events),
            'first_used': datetime.fromtimestamp(events[0].timestamp).isoformat(),
            'last_used': datetime.fromtimestamp(events[-1].timestamp).isoformat(),
            'usage_by_day': {day_names[d]: c for d, c in sorted(day_counts.items())},
            'usage_by_hour': dict(sorted(hour_counts.items())),
            'pattern': {
                'peak_days': [day_names[d] for d in pattern.peak_days] if pattern else [],
                'peak_hours': pattern.peak_hours if pattern else [],
                'confidence': round(pattern.confidence, 2) if pattern else 0,
                'avg_uses_per_week': round(pattern.avg_uses_per_week, 1) if pattern else 0
            },
            'related_agents': self._get_related_agents(agent_id),
            'recent_queries': [e.query for e in events[-5:]]
        }
    
# Integration helper for AgentSearch,
def create_usage_aware_select(searcher, tracker: UsagePatternTracker):
    """
    Wraps AgentSearch.select() to automatically record usage patterns.
    
    Usage:
        tracker = UsagePatternTracker('usage_data.json')
        smart_select = create_usage_aware_select(searcher, tracker)
        agents = smart_select(query, llm_call)
    """
    original_select = searcher.select
    
    def tracked_select(query: str, llm_call, **kwargs) -> list:
        agents = original_select(query, llm_call, **kwargs)
        
        # Record usage for each selected agent
        for agent in agents:
            tracker.record_usage(
                agent_id=agent.id,
                agent_type=agent.agent_type,
                query=query,
                agent_name=agent.name
            )
        
        return agents
    
    return tracked_select
