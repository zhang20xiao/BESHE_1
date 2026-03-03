"""
机车检修数字孪生系统 - 边缘代理完整实现
包括：MQTT 客户端、传感器模拟器、配置管理
"""

import json
import random
import time
import signal
import sys
import logging
from datetime import datetime
from typing import Dict, Any, Callable, Optional
import paho.mqtt.client as mqtt

# ======================== 日志配置 ========================
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - [%(levelname)s] - %(message)s'
)
logger = logging.getLogger(__name__)

# ======================== MQTT 配置 ========================
MQTT_CONFIG = {
    'broker_host': 'localhost',
    'broker_port': 1883,
    'client_id': 'locomotive_edge_agent_001',
    'keepalive': 60
}

SENSOR_CONFIG = {
    'machine_id': 'LOCO-2024-001',
    'machine_name': '东风号机车',
    'machine_type': 'CRH380D',
    'publish_interval': 2,
    'sensors': {
        'voltage': {'min': 220.0, 'max': 240.0, 'unit': 'V', 'normal': 230.0},
        'vibration': {'min': 0.0, 'max': 10.0, 'unit': 'mm/s', 'normal': 2.0},
        'temperature': {'min': 20.0, 'max': 80.0, 'unit': '°C', 'normal': 40.0}
    }
}

MQTT_TOPICS = {
    'publish': f'machine/{SENSOR_CONFIG["machine_id"]}/sensors/data',
    'subscribe': f'machine/{SENSOR_CONFIG["machine_id"]}/commands',
    'status': f'machine/{SENSOR_CONFIG["machine_id"]}/status'
}

# ======================== MQTT 客户端类 ========================
class MQTTClient:
    """MQTT 客户端类 - 处理与 MQTT Broker 的通信"""

    def __init__(self, broker_host: str, broker_port: int, client_id: str, keepalive: int = 60):
        """初始化 MQTT 客户端"""
        self.client = mqtt.Client(client_id=client_id)
        self.broker_host = broker_host
        self.broker_port = broker_port
        self.keepalive = keepalive
        self._is_online = False
        self._callbacks = {}

        # 设置回调函数
        self.client.on_connect = self._on_connect
        self.client.on_disconnect = self._on_disconnect
        self.client.on_message = self._on_message

    def connect(self) -> bool:
        """连接到 MQTT Broker"""
        try:
            logger.info(f'🔗 正在连接到 MQTT Broker: {self.broker_host}:{self.broker_port}')
            self.client.connect(self.broker_host, self.broker_port, self.keepalive)
            self.client.loop_start()
            logger.info('✓ MQTT 连接已启动')
            return True
        except Exception as e:
            logger.error(f'✗ MQTT 连接失败: {e}')
            return False

    def disconnect(self):
        """断开 MQTT 连接"""
        try:
            logger.info('🔌 正在断开 MQTT 连接...')
            self.client.loop_stop()
            self.client.disconnect()
            logger.info('✓ MQTT 连接已断开')
        except Exception as e:
            logger.error(f'✗ 断开连接失败: {e}')

    def is_online(self) -> bool:
        """检查连接状态"""
        return self._is_online

    def publish(self, topic: str, payload: str, qos: int = 1) -> bool:
        """发布消息到指定主题"""
        if not self._is_online:
            logger.warning(f'⚠ 尚未连接到 Broker，无法发布消息')
            return False

        try:
            result = self.client.publish(topic, payload, qos)
            return result.rc == mqtt.MQTT_ERR_SUCCESS
        except Exception as e:
            logger.error(f'发布消息失败: {e}')
            return False

    def subscribe(self, topic: str, callback: Optional[Callable] = None, qos: int = 1) -> bool:
        """订阅主题"""
        try:
            if callback:
                self._callbacks[topic] = callback
            result = self.client.subscribe(topic, qos)
            if result[0] == mqtt.MQTT_ERR_SUCCESS:
                logger.info(f'✓ 已订阅主题: {topic}')
                return True
            return False
        except Exception as e:
            logger.error(f'订阅失败: {e}')
            return False

    # 内部回调函数
    def _on_connect(self, client, userdata, flags, rc):
        """连接回调"""
        if rc == 0:
            logger.info('✓ 已连接到 MQTT Broker')
            self._is_online = True
        else:
            logger.error(f'✗ 连接失败，返回码: {rc}')
            self._is_online = False

    def _on_disconnect(self, client, userdata, rc):
        """断开连接回调"""
        self._is_online = False
        if rc == 0:
            logger.info('✓ 已断开连接')
        else:
            logger.warning(f'⚠ 意外断开，返回码: {rc}')

    def _on_message(self, client, userdata, msg):
        """消息接收回调"""
        try:
            payload = msg.payload.decode('utf-8')
            if msg.topic in self._callbacks:
                self._callbacks[msg.topic](payload)
            else:
                logger.info(f'📨 收到消息 [{msg.topic}]: {payload}')
        except Exception as e:
            logger.error(f'处理消息失败: {e}')


# ======================== 传感器模拟器类 ========================
class SensorSimulator:
    """传感器模拟器 - 生成逼真的机车运行数据"""

    def __init__(self, machine_id: str, sensor_config: Dict[str, Any]):
        """初始化传感器模拟器"""
        self.machine_id = machine_id
        self.machine_name = sensor_config.get('machine_name', 'Unknown')
        self.machine_type = sensor_config.get('machine_type', 'Unknown')
        self.sensor_config = sensor_config.get('sensors', {})

        # 当前值（用于平滑过渡）
        self._current_voltage = sensor_config['sensors']['voltage']['normal']
        self._current_vibration = sensor_config['sensors']['vibration']['normal']
        self._current_temperature = sensor_config['sensors']['temperature']['normal']

    def generate_sensor_data(self) -> Dict[str, float]:
        """生成一组传感器数据"""
        # ================== 电压模拟（平滑变化）==================
        voltage_change = random.uniform(-1.0, 1.0)
        self._current_voltage += voltage_change * 0.5
        voltage_config = self.sensor_config['voltage']
        self._current_voltage = max(
            voltage_config['min'],
            min(voltage_config['max'], self._current_voltage)
        )

        # ================== 振动模拟（偶有峰值）==================
        vibration_change = random.uniform(-0.5, 0.5)
        if random.random() < 0.3:  # 30% 概率产生异常振动
            vibration_change += random.uniform(0, 2.0)
        self._current_vibration += vibration_change * 0.3
        self._current_vibration = max(0, self._current_vibration)
        vibration_config = self.sensor_config['vibration']
        self._current_vibration = min(vibration_config['max'], self._current_vibration)

        # ================== 温度模拟（逐步上升）==================
        temperature_change = random.uniform(-0.3, 0.5)
        temperature_config = self.sensor_config['temperature']
        if self._current_temperature > temperature_config['normal'] + 15:
            temperature_change -= 0.2  # 冷却效应
        self._current_temperature += temperature_change * 0.5
        self._current_temperature = max(
            temperature_config['min'],
            min(temperature_config['max'], self._current_temperature)
        )

        return {
            'voltage': round(self._current_voltage, 2),
            'vibration': round(self._current_vibration, 2),
            'temperature': round(self._current_temperature, 2)
        }

    def generate_json_payload(self) -> str:
        """生成 JSON 格式的数据负载"""
        sensor_data = self.generate_sensor_data()

        payload = {
            'metadata': {
                'machine_id': self.machine_id,
                'machine_name': self.machine_name,
                'machine_type': self.machine_type,
                'timestamp': datetime.now().isoformat(),
                'timezone': 'UTC+8'
            },
            'sensors': {
                'voltage': {
                    'value': sensor_data['voltage'],
                    'unit': 'V',
                    'status': self._get_voltage_status(sensor_data['voltage'])
                },
                'vibration': {
                    'value': sensor_data['vibration'],
                    'unit': 'mm/s',
                    'status': self._get_vibration_status(sensor_data['vibration'])
                },
                'temperature': {
                    'value': sensor_data['temperature'],
                    'unit': '°C',
                    'status': self._get_temperature_status(sensor_data['temperature'])
                }
            },
            'statistics': {
                'collection_time_ms': round(time.time() * 1000),
                'data_quality': 'normal'
            }
        }

        return json.dumps(payload, ensure_ascii=False)

    def _get_voltage_status(self, voltage: float) -> str:
        """判断电压状态"""
        if voltage < 210.0 or voltage > 250.0:
            return 'critical'
        elif voltage < 215.0 or voltage > 245.0:
            return 'warning'
        return 'normal'

    def _get_vibration_status(self, vibration: float) -> str:
        """判断振动状态"""
        if vibration > 8.0:
            return 'critical'
        elif vibration > 5.0:
            return 'warning'
        return 'normal'

    def _get_temperature_status(self, temperature: float) -> str:
        """判断温度状态"""
        if temperature > 75.0:
            return 'critical'
        elif temperature > 60.0:
            return 'warning'
        return 'normal'


# ======================== 边缘代理主类 ========================
class EdgeAgent:
    """边缘代理 - 协调数据采集和发送"""

    def __init__(self):
        """初始化边缘代理"""
        self.mqtt_client = MQTTClient(
            broker_host=MQTT_CONFIG['broker_host'],
            broker_port=MQTT_CONFIG['broker_port'],
            client_id=MQTT_CONFIG['client_id'],
            keepalive=MQTT_CONFIG['keepalive']
        )

        self.sensor_simulator = SensorSimulator(
            machine_id=SENSOR_CONFIG['machine_id'],
            sensor_config=SENSOR_CONFIG
        )

        self.is_running = False

    def handle_signal(self, signum, frame):
        """信号处理函数"""
        logger.info('\n✋ 正在关闭边缘代理...')
        self.is_running = False

    def start(self):
        """启动边缘代理"""
        signal.signal(signal.SIGINT, self.handle_signal)
        signal.signal(signal.SIGTERM, self.handle_signal)

        logger.info('=' * 70)
        logger.info('🚂 机车检修数字孪生系统 - 边缘代理启动')
        logger.info('=' * 70)

        # 连接到 MQTT Broker
        if not self.mqtt_client.connect():
            logger.error('✗ 无法连接到 MQTT Broker，程序退出')
            return

        time.sleep(2)

        if not self.mqtt_client.is_online():
            logger.error('✗ MQTT 连接未建立，程序退出')
            return

        # 订阅命令主题
        self.mqtt_client.subscribe(
            topic=MQTT_TOPICS['subscribe'],
            callback=self._handle_command
        )

        self.is_running = True
        publish_interval = SENSOR_CONFIG['publish_interval']

        logger.info(f'✓ 传感器数据将每 {publish_interval} 秒发送一次')
        logger.info(f'✓ 发布主题: {MQTT_TOPICS["publish"]}')
        logger.info('=' * 70 + '\n')

        # 主循环
        data_count = 0
        while self.is_running:
            try:
                sensor_data = self.sensor_simulator.generate_sensor_data()
                json_payload = self.sensor_simulator.generate_json_payload()

                self.mqtt_client.publish(
                    topic=MQTT_TOPICS['publish'],
                    payload=json_payload,
                    qos=1
                )

                data_count += 1
                logger.info(
                    f'[数据 #{data_count:04d}] '
                    f'电压: {sensor_data["voltage"]:6.1f}V | '
                    f'振动: {sensor_data["vibration"]:6.1f}mm/s | '
                    f'温度: {sensor_data["temperature"]:6.1f}°C'
                )

                time.sleep(publish_interval)

            except KeyboardInterrupt:
                self.is_running = False
            except Exception as e:
                logger.error(f'✗ 发送数据时出错: {e}')
                time.sleep(1)

        self.shutdown()

    def _handle_command(self, payload: str):
        """处理来自云端的命令"""
        logger.info(f'📨 收到远程命令: {payload}')

    def shutdown(self):
        """优雅关闭"""
        logger.info('正在断开 MQTT 连接...')
        self.mqtt_client.disconnect()
        logger.info('✓ 边缘代理已停止')


# ======================== 程序入口 ========================
if __name__ == '__main__':
    agent = EdgeAgent()
    agent.start()
