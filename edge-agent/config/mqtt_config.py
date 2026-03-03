"""
MQTT 配置文件
存储 MQTT Broker 连接参数和相关配置
"""

# MQTT Broker 配置
MQTT_CONFIG = {
    # MQTT Broker 地址
    'broker_host': 'localhost',
    # MQTT Broker 端口
    'broker_port': 1883,
    # MQTT 连接超时时间（秒）
    'keepalive': 60,
    # 客户端 ID
    'client_id': 'machine-edge-agent-001',
    # MQTT 协议版本
    'protocol': 'MQTTv311',
}

# 传感器配置
SENSOR_CONFIG = {
    # 发布数据的间隔（秒）
    'publish_interval': 2,
    # 机车 ID
    'machine_id': 'LOCOMOTIVE-001',
    # 传感器类型和范围
    'sensors': {
        # 电压传感器（单位：V）
        'voltage': {
            'min': 220,
            'max': 240,
            'normal_range': [220, 240],
            'alert_threshold': 200,
        },
        # 振动传感器（单位：mm/s）
        'vibration': {
            'min': 0,
            'max': 100,
            'normal_range': [0, 50],
            'alert_threshold': 80,
        },
        # 温度传感器（单位：°C）
        'temperature': {
            'min': 20,
            'max': 80,
            'normal_range': [20, 50],
            'alert_threshold': 60,
        },
    }
}

# MQTT 主题配置
MQTT_TOPICS = {
    # 发布机车数据的主题
    'publish': 'machine/locomotive/001/sensors',
    # 订阅控制命令的主题（可选）
    'subscribe': 'machine/locomotive/001/commands',
}
