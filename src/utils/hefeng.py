import requests
import os
from dotenv import load_dotenv

load_dotenv()
MY_API_KEY = os.getenv("HEFENG_WEATHER_API_KEY")
HOST = os.getenv("HEFENG_WEATHER_API_HOST")


def get_city_id_by_name(city_name: str):
    """根据名称查询和风天气城市ID（返回最匹配的1个ID；找不到返回 None）"""
    if not MY_API_KEY or not HOST:
        return None

    url = HOST + "/geo/v2/city/lookup"
    params = {
        "location": city_name,
        "key": MY_API_KEY,
        "lang": "zh",
        "number": 1
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        result = response.json()

        if result.get("code") != "200":
            return None

        raw_city_list = result.get("location", [])
        if not raw_city_list:
            return None

        # 取第一个最匹配
        return raw_city_list[0].get("id")

    except requests.exceptions.RequestException:
        return None

#返回简单数据
def print_weather_all_data(city_id: str, target_dates):
    """
    你原来的函数名保留，但不再 print，改为返回字符串（方便当 tool 用）
    target_dates: list[str]
    """
    if not MY_API_KEY or not HOST:
        return "天气工具未配置：缺少 HEFENG_WEATHER_API_KEY 或 HEFENG_WEATHER_API_HOST"

    url = HOST + "/v7/weather/7d"
    params = {
        "location": city_id,
        "key": MY_API_KEY,
        "lang": "zh"
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        weather_data = response.json()

        if weather_data.get("code") != "200":
            return f"接口请求失败：{weather_data.get('code')} - {weather_data.get('msg', '')}"

        all_daily_data = weather_data.get("daily", [])
        lines = []
        lines.append(f"城市ID：{city_id} | 指定日期天气")

        matched_count = 0
        for target_date in target_dates:
            matched_data = None
            for day in all_daily_data:
                if day.get("fxDate") == target_date:
                    matched_data = day
                    break

            if matched_data:
                matched_count += 1
                # 极简展示：你想更短/更长都可以改这里
                lines.append(
                    f"- {target_date}: {matched_data.get('textDay','')} "
                    f"{matched_data.get('tempMin','')}~{matched_data.get('tempMax','')}°C"
                )
            else:
                lines.append(f"- {target_date}: 未查询到（可能超出7天范围或日期格式错误）")

        lines.append(f"共查询 {len(target_dates)} 个日期，匹配到 {matched_count} 个有效日期")
        return "\n".join(lines)

    except requests.exceptions.RequestException as e:
        return f"请求失败：{e}"

#返回详细数据
# def print_weather_all_data(city_id, target_dates):
#     """
#     极简函数：传入城市ID，格式化输出和风天气7天预报的所有返回数据（全字段）
#     :param city_id: 城市ID（如101010100）
#     :param target_dates: 目标日期列表（如 ["2026-02-23", "2026-02-24"]）
#     :return: str（完整格式化文本，供 Agent 使用）
#     """
#     url = HOST + "/v7/weather/7d"
#     params = {
#         "location": city_id,
#         "key": MY_API_KEY,
#         "lang": "zh"
#     }

#     lines = []  # ✅ 用来收集所有输出

#     try:
#         response = requests.get(url, params=params, timeout=10)
#         response.raise_for_status()
#         weather_data = response.json()

#         if weather_data.get("code") != "200":
#             return f"接口请求失败：{weather_data.get('code')} - {weather_data.get('msg', '')}"

#         # 标题（保留你原来的格式，只补上 city_id）
#         lines.append("=" * 60)
#         lines.append(f"城市ID：{city_id} | 指定日期天气数据")
#         lines.append("=" * 60)

#         matched_count = 0
#         all_daily_data = weather_data.get("daily", [])

#         for target_date in target_dates:
#             matched_data = None
#             for day in all_daily_data:
#                 if day.get("fxDate") == target_date:
#                     matched_data = day
#                     break

#             if matched_data:
#                 matched_count += 1
#                 lines.append(f"\n【{target_date} 天气数据】")
#                 for key, value in matched_data.items():
#                     lines.append(f"  {key}: {value}")
#             else:
#                 lines.append(f"\n⚠️  未查询到 {target_date} 的天气数据（超出7天范围或格式错误）")

#         lines.append(f"\n✅ 共查询 {len(target_dates)} 个日期，匹配到 {matched_count} 个有效日期")
#         return "\n".join(lines)

#     except requests.exceptions.RequestException as e:
#         return f"请求失败：{e}"

def hefeng_weather(location: str, target_dates: list[str]) -> str:
    """
    查询指定省/市在指定日期列表的天气。

    参数:
        location: 省或市名称，例如 "杭州","浙江"
        target_dates: 日期字符串数组，例如 ["2026-02-23","2026-02-24"]

    返回:
        格式化后的天气文本
    """
    if not location:
        return "请提供地区（省或市）。"

    if not target_dates:
        return "请提供目标日期（如 2026-02-23）。"

    city_id = get_city_id_by_name(location)
    if not city_id:
        return f"未找到 {location} 对应的城市ID。"

    return print_weather_all_data(city_id, target_dates)


if __name__ == "__main__":
    # 调试用：命令行运行看看
    print(hefeng_weather("黑龙江",["2026-02-23","2026-05-15"]))