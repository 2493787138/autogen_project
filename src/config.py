import os
from dotenv import load_dotenv
from autogen_ext.models.openai import OpenAIChatCompletionClient
from autogen_core.models import ModelInfo

load_dotenv()

# 文件与代码执行统一工作目录，与 Docker 挂载路径一致
WORKSPACE_DIR = os.getenv("WORKSPACE_DIR", "/app/workspace")

def get_api_key():
    return os.getenv("QWEN_API_KEY")

def get_api_base():
    return os.getenv("QWEN_API_KEYURL")

def get_client(ModelName):
    client = OpenAIChatCompletionClient(
            model=ModelName,
            api_key=get_api_key(),
            base_url=get_api_base(),
            model_info=ModelInfo(
                vision=False,
                function_calling=True,
                json_output=True,
                family="unknown",
                parallel_tool_calls=False,
                structured_output=False

            )
        )
    return client