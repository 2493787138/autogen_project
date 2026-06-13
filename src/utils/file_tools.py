import os
from pathlib import Path

from config import WORKSPACE_DIR

BASE_DIR = Path(WORKSPACE_DIR).resolve()

def list_files(subdir: str = ".") -> str:
    """
    递归列出工作目录中的所有文件和文件夹。

    参数:
        subdir: 要查看的子目录，相对于 /app/workspace 的路径。

    返回:
        目录中的所有文件和文件夹（递归）。
    """
    target_dir = (BASE_DIR / subdir).resolve()

    # 防止越权访问
    if not str(target_dir).startswith(str(BASE_DIR)):
        return "错误：访问路径超出工作目录范围。"

    if not target_dir.exists():
        return f"路径不存在: {subdir}"

    items = []

    for p in target_dir.rglob("*"):
        rel_path = p.relative_to(BASE_DIR)

        if p.is_dir():
            items.append(f"DIR  {rel_path}")
        else:
            items.append(f"FILE {rel_path}")

    if not items:
        return "目录为空。"

    return "\n".join(sorted(items))

def find_files(keyword: str, max_results: int = 5) -> list[str]:
    """
    在 /app/workspace 中递归搜索文件名包含指定关键字的文件。

    参数:
        keyword: 要搜索的文件名关键字（不区分大小写）
        max_results: 最多返回多少个结果

    返回:
        匹配文件的相对路径列表（相对于 /app/workspace）
    """

    if not keyword:
        return []

    matches = []
    keyword_lower = keyword.lower()

    for p in BASE_DIR.rglob("*"):
        if p.is_file() and keyword_lower in p.name.lower():
            rel_path = p.relative_to(BASE_DIR)
            matches.append(str(rel_path))

        if len(matches) >= max_results:
            break

    return matches

def create_files(paths: list[str]) -> str:
    """
    在 /app/workspace 中创建一个或多个文件。

    参数:
        paths: 要创建的文件路径列表（相对于 /app/workspace）

    返回:
        每个文件的创建结果
    """

    results = []

    for path in paths:
        target = (BASE_DIR / path).resolve()

        if not str(target).startswith(str(BASE_DIR)):
            results.append(f"{path} -> 错误：访问路径超出工作目录范围")
            continue

        if target.exists():
            results.append(f"{path} -> 创建失败：文件已存在")
            continue

        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.touch()
            results.append(f"{path} -> 创建成功")
        except Exception as e:
            results.append(f"{path} -> 创建失败：{str(e)}")

    return "\n".join(results)

def delete_files(paths: list[str]) -> str:
    """
    删除 /app/workspace 中的一个或多个文件。

    参数:
        paths: 要删除的文件路径列表（相对于 /app/workspace）

    返回:
        每个文件的删除结果
    """

    results = []

    for path in paths:
        target = (BASE_DIR / path).resolve()

        if not str(target).startswith(str(BASE_DIR)):
            results.append(f"{path} -> 错误：访问路径超出工作目录范围")
            continue

        if not target.exists():
            results.append(f"{path} -> 删除失败：文件不存在")
            continue

        if target.is_dir():
            results.append(f"{path} -> 删除失败：这是一个目录")
            continue

        try:
            target.unlink()
            results.append(f"{path} -> 删除成功")
        except Exception as e:
            results.append(f"{path} -> 删除失败：{str(e)}")

    return "\n".join(results)


def read_file(path: str, max_chars: int = 8000) -> str:
    """
    读取工作目录内的文本文件内容。

    参数:
        path: 相对于工作目录的文件路径
        max_chars: 最大返回字符数，超出部分截断并注明

    返回:
        文件内容或错误说明
    """
    target = (BASE_DIR / path).resolve()

    if not str(target).startswith(str(BASE_DIR)):
        return "错误：访问路径超出工作目录范围。"

    if not target.exists():
        return f"文件不存在: {path}"

    if target.is_dir():
        return f"错误：{path} 是目录，不是文件。"

    try:
        content = target.read_text(encoding="utf-8", errors="replace")
    except Exception as e:
        return f"读取失败: {str(e)}"

    if len(content) > max_chars:
        truncated = content[:max_chars]
        return f"{truncated}\n\n[内容已截断，共 {len(content)} 字符，仅显示前 {max_chars} 字符]"

    return content


def write_file(path: str, content: str) -> str:
    """
    将内容写入工作目录内的文件，自动创建父目录。

    参数:
        path: 相对于工作目录的文件路径
        content: 要写入的文本内容

    返回:
        写入结果说明
    """
    target = (BASE_DIR / path).resolve()

    if not str(target).startswith(str(BASE_DIR)):
        return "错误：访问路径超出工作目录范围。"

    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        return f"写入成功: {path}（{len(content)} 字符）"
    except Exception as e:
        return f"写入失败: {str(e)}"