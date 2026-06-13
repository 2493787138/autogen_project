from autogen_agentchat.agents import AssistantAgent
from autogen_core.models import ChatCompletionClient
from autogen_ext.models.openai import OpenAIChatCompletionClient
from autogen_core.models import ModelInfo
from config import get_client

from prompt.load_prompt import load_prompt

def build_summary():


    summary_agent = AssistantAgent(
        name="Summary",
        description="闲聊搭子和总结助手，或当回答问题的信息足够或无法进一步获取/已经出错时/没有其他更合适的agent时，调用它总结并给用户最终答案",
        system_message=load_prompt("summary"),
        model_client=get_client("qwen-flash"),
    )
    return summary_agent