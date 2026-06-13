from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.teams import RoundRobinGroupChat
from autogen_agentchat.ui import Console
from autogen_core.models import ChatCompletionClient
from autogen_ext.models.openai import OpenAIChatCompletionClient
from autogen_core.models import ModelInfo
from config import get_api_base, get_api_key


def build_agents():
    # 1) 模型客户端

    client = OpenAIChatCompletionClient(
        model="qwen-flash",
        api_key=get_api_key(),
        base_url=get_api_base(),
        model_info=ModelInfo(
            vision=False,
            function_calling=True,
            json_output=True,
            family="unknown",
            parallel_tool_calls=True,
            structured_output=False

        )
    )
        

    # 2) 三个最简单角色
    analyst = AssistantAgent(
        name="Analyst",
        model_client=client,
        system_message="You analyze the problem carefully and step by step."
    )
    critic = AssistantAgent(
        name="Critic",
        model_client=client,
        system_message="You point out flaws and suggest improvements."
    )
    summarizer = AssistantAgent(
        name="Summarizer",
        model_client=client,
        system_message=(
            "You only provide the final answer to the user.\n"
            "Return ONLY the final answer, no extra text.\n"
            "At the end, append exactly: FINAL"
        ),
    )

    # 3) Round-robin team
    return analyst, critic, summarizer