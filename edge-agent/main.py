"""
边缘代理主程序
协调 MQTT 客户端和传感器模拟器，实现数据采集和发送
"""

import time
import signal
import sys
import logging
from pathlib import Path

# 添加 config 目录到 Python 路径
sys.path.insert(0, str(Path(__file__).parent.parent / 'config'))

from config.mqtt_config import MQTT_CONFIG, SENSOR_CONFIG, MQTT_TOPICS
from src.mqtt_client import MQTTClient
from src.sensor_simulator import SensorSimulator

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - [%(levelname)s] - %(message)s'
)
logger = logging.getLogger(__name__)

class EdgeAgent:
    """
    边缘代理主类
    负责协调传感器数据采集和通过 MQTT 发送
    """

    def __init__(self):
        """初始化边缘代理"""
        # 初始化 MQTT 客户端
        self.mqtt_client = MQTTClient(
            broker_host=MQTT_CONFIG['broker_host'],
            broker_port=MQTT_CONFIG['broker_port'],
            client_id=MQTT_CONFIG['client_id'],
            keepalive=MQTT_CONFIG['keepalive']
        )

        # 初始化传感器模拟器
        self.sensor_simulator = SensorSimulator(
            machine_id=SENSOR_CONFIG['machine_id'],
            sensor_config=SENSOR_CONFIG
        )

        # 运行标志
        self.is_running = False

    def handle_signal(self, signum, frame):
        """
        信号处理函数
        用于捕获 Ctrl+C 信号，优雅关闭程序
        """
        logger.info('\n正在关闭边缘代理...')
        self.is_running = False

    def start(self):
        """
        启动边缘代理
        连接到 MQTT Broker 并开始发送传感器数据
        """
        # 注册信号处理函数
        signal.signal(signal.SIGINT, self.handle_signal)
        signal.signal(signal.SIGTERM, self.handle_signal)

        logger.info('=' * 60)
        logger.info('🚂 机车检修数字孪生系统 - 边缘代理启动')
        logger.info('=' * 60)

        # 连接到 MQTT Broker
        if not self.mqtt_client.connect():
            logger.error('无法连接到 MQTT Broker，程序退出')
            return

        # 等待连接建立
        time.sleep(2)

        if not self.mqtt_client.is_online():
            logger.error('MQTT 连接未建立，程序退出')
            return

        # 订阅命令主题（可用于远程控制）
        self.mqtt_client.subscribe(
            topic=MQTT_TOPICS['subscribe'],
            callback=self._handle_command
        )

        # 设置运行标志
        self.is_running = True
        publish_interval = SENSOR_CONFIG['publish_interval']

        logger.info(f'✓ 传感器数据将每 {publish_interval} 秒发送一次')
        logger.info(f'✓ 发布主题: {MQTT_TOPICS["publish"]}')
        logger.info('=' * 60 + '\n')

        # 主循环：周期性采集和发送数据
        data_count = 0
        while self.is_running:
            try:
                # 采集传感器数据
                sensor_data = self.sensor_simulator.generate_sensor_data()

                # 转换为 JSON 格式
                json_payload = self.sensor_simulator.generate_json_payload()

                # 发布到 MQTT
                self.mqtt_client.publish(
                    topic=MQTT_TOPICS['publish'],
                    payload=json_payload,
                    qos=1
                )

                # 控制台输出数据摘要
                data_count += 1
                logger.info(
                    f'[数据 #{data_count}] '
                    f'电压: {sensor_data["voltage"]:.1f}V | '
                    f'振动: {sensor_data["vibration"]:.1f}mm/s | '
                    f'温度: {sensor_data["temperature"]:.1f}°C'
                )

                # 等待下一个发送周期
                time.sleep(publish_interval)

            except KeyboardInterrupt:
                # 捕获 Ctrl+C
                self.is_running = False
            except Exception as e:
                logger.error(f'发送数据时出错: {e}')
                time.sleep(1)

        # 清理资源
        self.shutdown()

    def _handle_command(self, payload: str):
        """
        处理来自云端的命令

        Args:
            payload: 命令消息有效负载
        """
        logger.info(f'📨 收到远程命令: {payload}')
        # 这里可以添加处理远程命令的逻辑
        # 例如：改变采样频率、停止/启动传感器等

    def shutdown(self):
        """
        优雅关闭边缘代理
        断开 MQTT 连接并释放资源
        """
        logger.info('正在断开 MQTT 连接...')
        self.mqtt_client.disconnect()
        logger.info('✓ 边缘代理已停止')

def main():
    """程序入口点"""
    agent = EdgeAgent()
    agent.start()

if __name__ == '__main__':
    main()
