from autogen_agentchat.agents import AssistantAgent
from autogen_core.models import ChatCompletionClient
from autogen_ext.models.openai import OpenAIChatCompletionClient
from autogen_core.models import ModelInfo
from config import get_client
from utils.hefeng import hefeng_weather
from utils.tickets import query_tickets
from prompt.load_prompt import load_prompt

def build_secretary():
    
    SECRETARY_TOOLS = [hefeng_weather,query_tickets]

    secretary = AssistantAgent(
        name="Secretary",
        description="秘书，只负责行程安排包括天气查询，机票火车票的查询和行程记录",
        system_message=load_prompt("secretary"),
        model_client=get_client("qwen-turbo"),
        tools=SECRETARY_TOOLS, 
        reflect_on_tool_use=True,
    )
    return secretary