from langchain_core.tools import tool

@tool
def get_weather(city: str) -> str:
    """
    查询指定城市的天气信息。
    这是一个模拟工具，在实际项目中应替换为真实的天气 API 调用 (如 OpenWeatherMap)。
    
    Args:
        city: 城市名称，例如 "Beijing", "Shanghai", "New York"
        
    Returns:
        当前天气状况的描述。
    """
    # 模拟数据
    mock_weather_data = {
        "Beijing": "Sunny, 25°C, Wind: N 10km/h",
        "Shanghai": "Rainy, 22°C, Wind: E 15km/h",
        "New York": "Cloudy, 18°C, Wind: W 12km/h",
        "Tokyo": "Clear, 24°C, Wind: S 5km/h"
    }
    
    # 简单的模糊匹配
    for key in mock_weather_data:
        if key.lower() in city.lower():
            return mock_weather_data[key]
            
    return f"Weather data for {city} is not available locally. Assuming it's a nice day!"
