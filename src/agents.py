from typing import List, Dict, Any
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from langchain_openai import ChatOpenAI
# from langchain.agents import create_openai_functions_agent, AgentExecutor # Unused and causing import error
from langchain_core.runnables import RunnablePassthrough
from world_bible import WorldBible, CharacterProfile

class BaseAgent:
    def __init__(self, name: str, model_name: str = "gpt-4o"):
        self.name = name
        self.llm = ChatOpenAI(model=model_name, temperature=0.7)
    
    def run(self, input_text: str):
        raise NotImplementedError

class StoryWriterAgent(BaseAgent):
    """
    The Creative Director. Defines the high-level concept and creates characters.
    """
    def create_character(self, concept: str, world_bible: WorldBible) -> CharacterProfile:
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are the StoryWriter. Your goal is to create detailed, believable characters based on a user concept. "
                       "You must fill out every field of the CharacterProfile schema precisely."),
            ("user", "Create a character based on this concept: {concept}. "
                     "Existing characters: {existing_chars}")
        ])
        
        # In a real implementation, we would use structured output (LLM.with_structured_output)
        # For MVP, we will assume the LLM generates JSON that we parse, or we use PydanticOutputParser
        # This is a placeholder for the logic.
        
        chain = prompt | self.llm
        response = chain.invoke({
            "concept": concept,
            "existing_chars": [c.name for c in world_bible.get_all_characters()]
        })
        
        # Mock parsing logic for scaffold
        # In reality, this would be a robust parsing of 'response.content' into CharacterProfile
        print(f"[StoryWriter] Generated profile for concept: {concept}")
        return None # Return None for scaffold, implementation needed

class StoryPlannerAgent(BaseAgent):
    """
    The Director/Scene Setter. Determines the scene flow.
    """
    def set_scene(self, context: str):
        # Logic to define location, time, and participating characters
        pass

class CharacterAgent:
    """
    An agent representing a specific character profile.
    """
    def __init__(self, profile: CharacterProfile, model_name: str = "gpt-4o"):
        self.profile = profile
        self.llm = ChatOpenAI(model=model_name, temperature=0.9) # Higher temp for creativity
        self.system_prompt = self._build_system_prompt()

    def _build_system_prompt(self) -> str:
        p = self.profile
        return (f"You are {p.name}. You are a {p.age} year old {p.occupation}. "
                f" motivation: {p.motivation}. "
                f"Stats: Ambition: {p.ambitions}, Fear: {p.biggest_fear}. "
                f"Deep secrets: {p.last_thing_stolen}. "
                "React to the world authentically based on this profile.")

    def react(self, scene_context: str, other_chars_actions: str) -> str:
        messages = [
            SystemMessage(content=self.system_prompt),
            HumanMessage(content=f"Scene: {scene_context}\nOthers: {other_chars_actions}\nWhat do you do/say?")
        ]
        response = self.llm.invoke(messages)
        return response.content

class StoryMasterAgent(BaseAgent):
    """
    The Dungeon Master. Resolves conflicts and determines outcomes.
    """
    def resolve(self, scene_setup: str, character_actions: List[str]) -> str:
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are the StoryMaster (Dungeon Master). You oversee the world. "
                       "Given the scene setup and the intended actions of the characters, determine the outcome. "
                       "Be fair, realistic, and drive the plot forward."),
            ("user", "Scene: {scene}\nActions: {actions}\nWhat happens?")
        ])
        chain = prompt | self.llm
        response = chain.invoke({"scene": scene_setup, "actions": "\n".join(character_actions)})
        return response.content

class ChroniclerAgent(BaseAgent):
    """
    The Scribe. Updates the World Bible and writes the official draft.
    """
    def update_bible(self, outcome: str, world_bible: WorldBible):
        # Logic to parse outcome and update locations, items, or character states
        pass
    
    def write_draft(self, outcome: str) -> str:
        # Convert the raw outcome into prose
        pass

class CharacterAgentFactory:
    @staticmethod
    def create_agent(profile: CharacterProfile) -> CharacterAgent:
        return CharacterAgent(profile)
