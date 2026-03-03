"""
传感器数据模拟器
模拟机车的各种传感器数据，并生成 JSON 格式的数据包
"""

import random
import json
from datetime import datetime
from typing import Dict, Any

class SensorSimulator:
    """
    传感器模拟器类
    用于生成真实的机车传感器数据
    """

    def __init__(self, machine_id: str, sensor_config: Dict[str, Any]):
        """
        初始化传感器模拟器

        Args:
            machine_id: 机车 ID
            sensor_config: 传感器配置字典
        """
        self.machine_id = machine_id
        self.sensor_config = sensor_config
        # 用于生成波动的基础值
        self._base_values = {
            'voltage': 230,
            'vibration': 25,
            'temperature': 35,
        }

    def _generate_sensor_value(self, sensor_type: str) -> float:
        """
        生成单个传感器数据

        Args:
            sensor_type: 传感器类型（voltage/vibration/temperature）

        Returns:
            生成的传感器值
        """
        config = self.sensor_config['sensors'][sensor_type]
        base_value = self._base_values[sensor_type]

        # 添加高斯噪声，使数据更加真实
        noise = random.gauss(0, config['max'] * 0.05)  # 标准差为最大值的 5%
        value = base_value + noise

        # 限制在配置范围内
        value = max(config['min'], min(config['max'], value))

        return round(value, 2)

    def generate_sensor_data(self) -> Dict[str, Any]:
        """
        生成完整的传感器数据包

        Returns:
            包含所有传感器数据的字典
        """
        # 获取当前时间戳（ISO 8601 格式）
        timestamp = datetime.utcnow().isoformat() + 'Z'

        # 构建传感器数据字典
        sensor_data = {
            # 机车基本信息
            'machine_id': self.machine_id,
            'timestamp': timestamp,

            # 传感器读数
            'voltage': self._generate_sensor_value('voltage'),          # 电压（V）
            'vibration': self._generate_sensor_value('vibration'),      # 振动（mm/s）
            'temperature': self._generate_sensor_value('temperature'),  # 温度（°C）

            # 数据质量标志
            'data_quality': 'good',
            'status': 'normal',
        }

        return sensor_data

    def generate_json_payload(self) -> str:
        """
        生成 JSON 格式的数据有效负载

        Returns:
            JSON 格式的字符串
        """
        sensor_data = self.generate_sensor_data()
        return json.dumps(sensor_data, ensure_ascii=False, indent=2)

    def get_latest_data(self) -> Dict[str, Any]:
        """
        获取最新的传感器数据

        Returns:
            传感器数据字典
        """
        return self.generate_sensor_data()
