"""
Sample database of 25 diverse execution agents.
Demonstrates the agent overload problem and how the search funnel solves it.

NOTE: This file was generated with an LLM to populate realistic agent data.
"""

from agent_search_open_sesame import Agent, AgentSearch
import time

def create_sample_agents() -> list[Agent]:
    """
    Creates 25 diverse execution agents representing a realistic user's agent roster
    after several days of use.
    """
    
    # Base timestamp for varied recency (simulating different usage patterns)
    now = time.time()
    
    agents = [
        # Email agents (most common - people interact with lots of contacts)
        Agent(
            id="email-alice-work",
            name="Email to Alice (Work)",
            summary="Handles all work-related email correspondence with Alice Johnson from the marketing team. Knows her preferences for brief updates and Monday meeting schedules.",
            entities=("alice", "alice johnson", "marketing"),
            agent_type="email",
            last_used=now - 3600  # Used 1 hour ago
        ),
        
        Agent(
            id="email-bob-manager",
            name="Email to Bob (Manager)",
            summary="Manages email with Bob Chen, your direct manager. Handles weekly reports, PTO requests, and project status updates.",
            entities=("bob", "bob chen", "manager"),
            agent_type="email",
            last_used=now - 7200  # Used 2 hours ago
        ),
        
        Agent(
            id="email-client-acme",
            name="Email to Acme Corp Client",
            summary="Handles client communication with Acme Corp. Maintains professional tone and tracks project deliverables and invoices.",
            entities=("acme", "acme corp", "client"),
            agent_type="email",
            last_used=now - 86400  # Used 1 day ago
        ),
        
        Agent(
            id="email-sarah-legal",
            name="Email to Sarah (Legal)",
            summary="Communicates with Sarah Martinez from legal department. Handles contract reviews, compliance questions, and NDA requests.",
            entities=("sarah", "sarah martinez", "legal"),
            agent_type="email",
            last_used=now - 172800  # Used 2 days ago
        ),
        
        Agent(
            id="email-vendor-techsupply",
            name="Email to TechSupply Vendor",
            summary="Manages vendor communications with TechSupply for hardware and software procurement. Tracks orders and handles support tickets.",
            entities=("techsupply", "vendor", "tech supply"),
            agent_type="email",
            last_used=now - 259200  # Used 3 days ago
        ),
        
        # Additional email agents for bulk testing
        Agent(
            id="email-david-engineering",
            name="Email to David (Engineering)",
            summary="Handles technical discussions with David Park from engineering. Coordinates on API designs, code reviews, and deployment schedules.",
            entities=("david", "david park", "engineering"),
            agent_type="email",
            last_used=now - 14400  # Used 4 hours ago
        ),
        
        Agent(
            id="email-emma-hr",
            name="Email to Emma (HR)",
            summary="Communicates with Emma Wilson from HR about benefits, onboarding, and company policies.",
            entities=("emma", "emma wilson", "hr", "human resources"),
            agent_type="email",
            last_used=now - 43200  # Used 12 hours ago
        ),
        
        Agent(
            id="email-frank-finance",
            name="Email to Frank (Finance)",
            summary="Handles expense reports and budget approvals with Frank Thompson from the finance team.",
            entities=("frank", "frank thompson", "finance", "expenses"),
            agent_type="email",
            last_used=now - 172800  # Used 2 days ago
        ),
        
        Agent(
            id="email-grace-design",
            name="Email to Grace (Design)",
            summary="Coordinates with Grace Liu from the design team on UI mockups, brand assets, and user research findings.",
            entities=("grace", "grace liu", "design", "ui"),
            agent_type="email",
            last_used=now - 21600  # Used 6 hours ago
        ),
        
        Agent(
            id="email-henry-sales",
            name="Email to Henry (Sales)",
            summary="Works with Henry Martinez from sales on lead updates, customer feedback, and deal progress.",
            entities=("henry", "henry martinez", "sales"),
            agent_type="email",
            last_used=now - 28800  # Used 8 hours ago
        ),
        
        Agent(
            id="email-iris-support",
            name="Email to Iris (Support)",
            summary="Escalates and discusses customer support tickets with Iris Chen from the support team.",
            entities=("iris", "iris chen", "support", "customer service"),
            agent_type="email",
            last_used=now - 36000  # Used 10 hours ago
        ),
        
        Agent(
            id="email-jack-devops",
            name="Email to Jack (DevOps)",
            summary="Coordinates deployments and infrastructure changes with Jack Brown from DevOps.",
            entities=("jack", "jack brown", "devops", "infrastructure"),
            agent_type="email",
            last_used=now - 7200  # Used 2 hours ago
        ),
        
        # Calendar and scheduling agents
        Agent(
            id="calendar-team-standup",
            name="Team Standup Scheduler",
            summary="Manages daily 9 AM team standup meetings. Handles rescheduling, sends reminders, and tracks attendance.",
            entities=("standup", "team meeting", "daily sync"),
            agent_type="calendar",
            last_used=now - 86400
        ),
        
        Agent(
            id="calendar-client-calls",
            name="Client Call Coordinator",
            summary="Schedules and manages client calls. Coordinates timezone differences, sends calendar invites, and prepares meeting agendas.",
            entities=("client call", "client meeting"),
            agent_type="calendar",
            last_used=now - 172800
        ),
        
        Agent(
            id="calendar-personal-gym",
            name="Gym Session Planner",
            summary="Schedules personal gym sessions at 6 AM on weekdays. Tracks workout routines and adjusts based on schedule conflicts.",
            entities=("gym", "workout", "exercise"),
            agent_type="calendar",
            last_used=now - 3600
        ),
        
        # Reminder agents
        Agent(
            id="reminder-lunch-prep",
            name="Lunch Preparation Reminder",
            summary="Daily reminder at 11:30 AM to prepare lunch. Includes meal suggestions and tracks what you've eaten recently.",
            entities=("lunch", "meal", "food"),
            agent_type="reminder",
            last_used=now - 7200
        ),
        
        Agent(
            id="reminder-project-deadline",
            name="Project Deadline Tracker",
            summary="Tracks Project Phoenix deadlines and sends reminders 3 days, 1 day, and 1 hour before due dates.",
            entities=("project phoenix", "deadline", "project"),
            agent_type="reminder",
            last_used=now - 14400  # Used 4 hours ago
        ),
        
        Agent(
            id="reminder-medication",
            name="Medication Reminder",
            summary="Daily reminder at 8 PM to take allergy medication. Tracks doses and refill schedule.",
            entities=("medication", "medicine", "pills"),
            agent_type="reminder",
            last_used=now - 86400
        ),
        
        Agent(
            id="reminder-water-intake",
            name="Water Intake Reminder",
            summary="Hourly reminder during work hours to drink water. Tracks daily hydration goals.",
            entities=("water", "hydration", "drink"),
            agent_type="reminder",
            last_used=now - 10800  # Used 3 hours ago
        ),
        
        # Search and research agents
        Agent(
            id="search-competitor-analysis",
            name="Competitor Analysis Researcher",
            summary="Searches for and analyzes competitor products, pricing, and market positioning. Focuses on SaaS companies in the productivity space.",
            entities=("competitor", "market research", "analysis"),
            agent_type="search",
            last_used=now - 259200
        ),
        
        Agent(
            id="search-restaurant-tokyo",
            name="Tokyo Restaurant Finder",
            summary="Searches for restaurant recommendations in Tokyo for upcoming business trip. Knows preferences for sushi and ramen, dietary restrictions.",
            entities=("tokyo", "restaurant", "japan", "dining"),
            agent_type="search",
            last_used=now - 432000  # Used 5 days ago
        ),
        
        Agent(
            id="search-tech-news",
            name="Tech News Aggregator",
            summary="Searches and curates tech news related to AI, cloud computing, and developer tools. Delivers daily digest.",
            entities=("tech news", "ai news", "technology"),
            agent_type="search",
            last_used=now - 7200
        ),
        
        Agent(
            id="search-academic-papers",
            name="Academic Paper Researcher",
            summary="Searches academic databases for papers on machine learning and NLP. Summarizes key findings and identifies relevant citations.",
            entities=("papers", "research", "academic", "arxiv"),
            agent_type="search",
            last_used=now - 172800
        ),
        
        # Analysis and data agents
        Agent(
            id="analysis-q3-budget",
            name="Q3 Budget Analyzer",
            summary="Analyzes Q3 budget spreadsheets, identifies overspending categories, and generates variance reports for finance team.",
            entities=("q3", "budget", "finance", "quarterly"),
            agent_type="analysis",
            last_used=now - 604800  # Used 7 days ago
        ),
        
        Agent(
            id="analysis-sales-metrics",
            name="Sales Metrics Dashboard",
            summary="Tracks and analyzes weekly sales metrics including conversion rates, pipeline value, and team performance. Creates visual reports.",
            entities=("sales", "metrics", "dashboard", "revenue"),
            agent_type="analysis",
            last_used=now - 172800
        ),
        
        Agent(
            id="analysis-user-feedback",
            name="User Feedback Analyzer",
            summary="Analyzes user feedback from support tickets and surveys. Identifies trends, sentiment, and feature requests.",
            entities=("feedback", "users", "survey", "support"),
            agent_type="analysis",
            last_used=now - 259200
        ),
        
        # Code and development agents
        Agent(
            id="code-review-pr",
            name="Pull Request Reviewer",
            summary="Reviews pull requests for code quality, security issues, and adherence to team style guide. Provides constructive feedback.",
            entities=("pr", "pull request", "code review", "github"),
            agent_type="code",
            last_used=now - 7200
        ),
        
        Agent(
            id="code-debug-assistant",
            name="Debug Assistant",
            summary="Helps debug Python and JavaScript errors. Analyzes stack traces, suggests fixes, and searches for similar issues on Stack Overflow.",
            entities=("debug", "error", "bug", "stack trace"),
            agent_type="code",
            last_used=now - 14400
        ),
        
        # Document and content agents
        Agent(
            id="document-meeting-notes",
            name="Meeting Notes Transcriber",
            summary="Transcribes meeting recordings into structured notes with action items, decisions, and participant list.",
            entities=("meeting notes", "notes", "transcription"),
            agent_type="document",
            last_used=now - 86400
        ),
        
        Agent(
            id="document-blog-writer",
            name="Blog Post Writer",
            summary="Drafts technical blog posts about software development best practices. Maintains consistent tone and includes code examples.",
            entities=("blog", "writing", "content", "article"),
            agent_type="document",
            last_used=now - 345600  # Used 4 days ago
        ),
        
        # Travel and logistics agents
        Agent(
            id="travel-sf-planner",
            name="San Francisco Trip Planner",
            summary="Plans upcoming San Francisco business trip. Books flights, hotels, manages itinerary, and tracks expenses.",
            entities=("san francisco", "sf", "trip", "travel"),
            agent_type="travel",
            last_used=now - 518400  # Used 6 days ago
        ),
        
        # Shopping and purchases
        Agent(
            id="shopping-office-supplies",
            name="Office Supplies Purchaser",
            summary="Manages recurring office supply orders. Tracks inventory, compares prices, and handles reorders when supplies run low.",
            entities=("office supplies", "supplies", "shopping"),
            agent_type="shopping",
            last_used=now - 432000
        ),
    ]
    
    return agents


def simulate_llm_call(prompt: str) -> str:
    """
    Simulates an LLM call for action classification.
    In production, this would use the OpenAI API.
    """
    # Simple rule-based classification for demo
    prompt_lower = prompt.lower()
    
    if "email" in prompt_lower:
        return "email"
    elif "calendar" in prompt_lower or "schedule" in prompt_lower or "meeting" in prompt_lower:
        return "calendar"
    elif "remind" in prompt_lower:
        return "reminder"
    elif "search" in prompt_lower or "find" in prompt_lower or "research" in prompt_lower:
        return "search"
    elif "analyz" in prompt_lower or "report" in prompt_lower or "metric" in prompt_lower:
        return "analysis"
    elif "code" in prompt_lower or "debug" in prompt_lower or "review" in prompt_lower:
        return "code"
    elif "document" in prompt_lower or "write" in prompt_lower or "note" in prompt_lower:
        return "document"
    elif "travel" in prompt_lower or "trip" in prompt_lower:
        return "travel"
    elif "shop" in prompt_lower or "buy" in prompt_lower or "purchase" in prompt_lower:
        return "shopping"
    else:
        return "general"


if __name__ == "__main__":
    # Create sample agents
    agents = create_sample_agents()
    
    print(f"Created {len(agents)} sample execution agents")
    print("\nAgent categories:")
    
    # Count agents by type
    from collections import Counter
    type_counts = Counter(agent.agent_type for agent in agents)
    for agent_type, count in sorted(type_counts.items()):
        print(f"  {agent_type}: {count}")
    
    print("\nSample agents:")
    for agent in agents[:5]:
        print(f"\n  ID: {agent.id}")
        print(f"  Name: {agent.name}")
        print(f"  Type: {agent.agent_type}")
        print(f"  Entities: {', '.join(agent.entities[:3])}")
        print(f"  Summary: {agent.summary[:80]}...")
