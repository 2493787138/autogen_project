from autogen_agentchat.conditions import MaxMessageTermination, TextMentionTermination
from autogen_agentchat.teams import SelectorGroupChat

from agent.file import build_file
from agent.secretary import build_secretary
from agent.summary import build_summary
from config import get_client


def build_team():
    SecretaryAgent = build_secretary()
    SummaryAgent = build_summary()
    FileAgent = build_file()

    termination = (
        TextMentionTermination("Final")
        | MaxMessageTermination(max_messages=12)
    )

    team = SelectorGroupChat(
        participants=[
            FileAgent,
            SecretaryAgent,
            SummaryAgent,
        ],
        model_client=get_client("qwen-turbo"),
        allow_repeated_speaker=True,
        termination_condition=termination,
    )

    return team
