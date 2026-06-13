from pathlib import Path


def load_prompt(name: str) -> str:
    """
    加载 prompt 目录下的 .md 文件内容

    示例:
        load_prompt("secretary") -> 读取 src/prompt/secretary.md
        load_prompt("file/reader") -> 读取 src/prompt/file/reader.md
    """
    current_dir = Path(__file__).resolve().parent

    # 支持子目录，如 file/reader -> file/reader.md
    prompt_path = current_dir / f"{name}.md"

    if not prompt_path.exists():
        raise FileNotFoundError(f"Prompt file not found: {prompt_path}")

    return prompt_path.read_text(encoding="utf-8")