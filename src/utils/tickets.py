import random
from datetime import datetime, timedelta


def query_tickets(start_station: str, end_station: str, departure_date: str) -> list[dict]:
    """
    火车票/机票查询工具

    参数:
        start_station: 起点车站
        end_station: 终点车站
        departure_date: 出发日期（格式: YYYY-MM-DD）

    返回:
        [
            {
                "车次/航班号": str,
                "出发时间": str,
                "到达时间": str,
                "余票": int
            }
        ]
    """

    if not start_station or not end_station or not departure_date:
        return []

    try:
        base_date = datetime.strptime(departure_date, "%Y-%m-%d")
    except ValueError:
        return []

    count = random.randint(0, 3)
    results = []

    for _ in range(count):
        # 随机生成编号（不区分交通方式）
        code_prefix = random.choice(["G", "D", "MU", "CA"])
        code = f"{code_prefix}{random.randint(100, 9999)}"

        hour = random.randint(6, 20)
        minute = random.choice([0, 15, 30, 45])

        departure_dt = base_date.replace(hour=hour, minute=minute)

        duration_hours = random.randint(1, 5)
        arrival_dt = departure_dt + timedelta(hours=duration_hours)

        results.append({
            "车次/航班号": code,
            "出发时间": departure_dt.strftime("%Y-%m-%d %H:%M"),
            "到达时间": arrival_dt.strftime("%Y-%m-%d %H:%M"),
            "余票": random.randint(0, 20)
        })

    return results





