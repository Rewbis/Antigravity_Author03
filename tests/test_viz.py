
import sys
import os

sys.path.append(os.path.abspath('c:/PythonProject01/Antigravity_AuthorBot_03/src'))
from world_bible import WorldBible, CharacterProfile, Location, Event

def test_viz():
    print("Initializing Bible...")
    bible = WorldBible(storage_path='data/test_bible.json')
    
    # Add dummy data
    if not bible.get_character("CHARA001"):
        c1 = CharacterProfile(id="CHARA001", name="Alice", archetype="Hero", age="20", occupation="None", 
                               happiness_in_work="", ambitions="", living_arrangements="", pets="", 
                               favourite_smell="", relaxation_methods="", treasured_possession="", 
                               dislikes_about_appearance="", last_thing_stolen="", last_naked_context="", 
                               last_told_i_love_you="", last_lie_and_why="", what_keeps_them_awake="", 
                               biggest_regret="", proudest_achievement="", unfulfilled_desires="", 
                               biggest_fear="", motivation="Test")
        bible.add_character(c1)

    if not bible.locations:
        l1 = Location(id="PLACE001", name="Tavern", description="A dark pub")
        l2 = Location(id="PLACE002", name="Castle", description="A stone fort")
        bible.add_location(l1)
        bible.add_location(l2)
    
    # Add events
    e1 = Event(id="EVENT001", name="Meeting", description="Alice meets Bob", timestamp="2023-01-01 10:00", 
               location_id="PLACE001", participating_characters=["CHARA001"])
    e2 = Event(id="EVENT002", name="Arrival", description="Alice arrives at Castle", timestamp="2023-01-01 12:00", 
               location_id="PLACE002", participating_characters=["CHARA001"])
    
    bible.add_event(e1)
    bible.add_event(e2)
    
    print("Exporting visualization...")
    bible.export_timeline_visualization(output_path='data/test_viz.html')
    
    if os.path.exists('data/test_viz.html'):
        print("SUCCESS: Visualization file created.")
    else:
        print("FAILURE: Visualization file not found.")

if __name__ == "__main__":
    test_viz()
