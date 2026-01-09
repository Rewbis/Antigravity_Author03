import json
import os
from datetime import datetime
from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field

class CharacterProfile(BaseModel):
    # IDs
    id: str = Field(..., description="Unique ID, e.g., CHARA001")
    name: str = Field(..., description="Full name of the character")
    archetype: str = Field(..., description="Succinct summary/role, used for agent placeholder")
    
    # Basic
    age: str
    occupation: str
    
    # Deep Dive
    happiness_in_work: str
    ambitions: str
    living_arrangements: str
    pets: str
    
    # Sensory/Personal
    favourite_smell: str
    relaxation_methods: str
    treasured_possession: str
    dislikes_about_appearance: str
    
    # Secrets/History
    last_thing_stolen: str
    last_naked_context: str
    last_told_i_love_you: str
    last_lie_and_why: str
    
    # Inner Life
    what_keeps_them_awake: str
    biggest_regret: str
    proudest_achievement: str
    unfulfilled_desires: str
    biggest_fear: str
    
    # Metadata
    tags: List[str] = []
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    motivation: str = Field(..., description="Current driving motivation")

class Location(BaseModel):
    id: str = Field(..., description="Unique ID, e.g., PLACE001")
    name: str
    description: str
    connected_locations: List[str] = [] # List of Location IDs
    tags: List[str] = []

class Event(BaseModel):
    id: str = Field(..., description="Unique ID, e.g., EVENT001")
    name: str
    description: str
    timestamp: str # ISO format or descriptive story time
    participating_characters: List[str] = [] # List of Character IDs
    location_id: Optional[str] = None
    outcome: str = ""

class WorldBible:
    def __init__(self, storage_path: str = "data/world_bible.json"):
        self.storage_path = storage_path
        self.characters: Dict[str, CharacterProfile] = {}
        self.locations: Dict[str, Location] = {}
        self.timeline: List[Event] = []
        self._load()

    def _load(self):
        if os.path.exists(self.storage_path):
            with open(self.storage_path, 'r') as f:
                data = json.load(f)
                for char_data in data.get('characters', []):
                    char = CharacterProfile(**char_data)
                    self.characters[char.id] = char
                for loc_data in data.get('locations', []):
                    loc = Location(**loc_data)
                    self.locations[loc.id] = loc
                for event_data in data.get('timeline', []):
                    event = Event(**event_data)
                    self.timeline.append(event)
    
    def save(self):
        data = {
            "characters": [c.dict() for c in self.characters.values()],
            "locations": [l.dict() for l in self.locations.values()],
            "timeline": [e.dict() for e in self.timeline]
        }
        os.makedirs(os.path.dirname(self.storage_path), exist_ok=True)
        with open(self.storage_path, 'w') as f:
            json.dump(data, f, indent=2)

    def add_character(self, profile: CharacterProfile):
        self.characters[profile.id] = profile
        self.save()

    def get_character(self, char_id: str) -> Optional[CharacterProfile]:
        return self.characters.get(char_id)

    def add_location(self, location: Location):
        self.locations[location.id] = location
        self.save()

    def add_event(self, event: Event):
        self.timeline.append(event)
        # Sort timeline by timestamp if possible, for now just append
        self.save()
    
    def get_all_characters(self) -> List[CharacterProfile]:
        return list(self.characters.values())

    def generate_next_id(self, prefix: str) -> str:
        # Simple ID generator
        count = 0
        if prefix == "CHARA":
            count = len(self.characters)
        elif prefix == "PLACE":
            count = len(self.locations)
        elif prefix == "EVENT":
            count = len(self.timeline)
        
        return f"{prefix}{count+1:03d}"

    def export_timeline_visualization(self, output_path: str = "data/timeline_viz.html"):
        """Exports the timeline as a self-contained HTML file with Mermaid.js diagram."""
        
        # Sort timeline
        sorted_events = sorted(self.timeline, key=lambda x: x.timestamp)
        
        mermaid_graph = ["sequenceDiagram", "    autonumber"]
        
        # Define Participants (Locations)
        # We only list locations that participate in events to keep it clean, or all locations.
        # Let's list all locations as participants.
        for loc in self.locations.values():
            safe_name = loc.name.replace(" ", "_").replace("'", "")
            mermaid_graph.append(f"    participant {loc.id} as {loc.name}")

        # Add a "Unknown/Offscreen" participant if needed
        mermaid_graph.append("    participant OFF as Offscreen")

        for event in sorted_events:
            # Timestamp note
            mermaid_graph.append(f"    Note over OFF: {event.timestamp}")
            
            # Identify location
            loc_id = event.location_id if event.location_id and event.location_id in self.locations else "OFF"
            
            # Event description
            mermaid_graph.append(f"    Note right of {loc_id}: {event.name}: {event.description}")
            
            # Character movements or presence
            # For this MVP, we just show characters are there. 
            # If we had "moved_from" data, we would draw arrows.
            # Without explicit movement data, we'll just show them active at the location.
            chars = ", ".join([self.characters[cid].name for cid in event.participating_characters if cid in self.characters])
            if chars:
                 mermaid_graph.append(f"    Note left of {loc_id}: Present: {chars}")

        mermaid_str = "\\n".join(mermaid_graph)
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>World Bible Timeline</title>
        </head>
        <body>
            <h1>Timeline Visualization</h1>
            <div class="mermaid">
            {mermaid_str}
            </div>
            <script type="module">
                import mermaid from 'https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.esm.min.mjs';
                mermaid.initialize({{ startOnLoad: true }});
            </script>
        </body>
        </html>
        """
        
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        print(f"Timeline visualization generated at {output_path}")
