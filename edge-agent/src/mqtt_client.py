"""
MQTT 客户端实现
负责与 MQTT Broker 的连接、消息发布和订阅管理
"""

import json
import logging
import paho.mqtt.client as mqtt
from typing import Callable, Optional
from datetime import datetime

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class MQTTClient:
    """
    MQTT 客户端类
    封装 paho-mqtt 库，提供更便利的接口
    """

    def __init__(self,
                 broker_host: str,
                 broker_port: int = 1883,
                 client_id: str = 'python-mqtt-client',
                 keepalive: int = 60):
        """
        初始化 MQTT 客户端

        Args:
            broker_host: MQTT Broker 地址
            broker_port: MQTT Broker 端口
            client_id: 客户端唯一标识
            keepalive: 心跳保活时间（秒）
        """
        self.broker_host = broker_host
        self.broker_port = broker_port
        self.client_id = client_id
        self.keepalive = keepalive

        # 创建 MQTT 客户端实例
        self.client = mqtt.Client(
            client_id=client_id,
            clean_session=True,
            protocol=mqtt.MQTTv311
        )

        # 注册回调函数
        self.client.on_connect = self._on_connect
        self.client.on_disconnect = self._on_disconnect
        self.client.on_message = self._on_message
        self.client.on_publish = self._on_publish

        # 存储用户自定义的消息回调
        self.message_callbacks = {}
        # 连接状态标志
        self.is_connected = False

    def _on_connect(self, client, userdata, flags, rc):
        """
        连接成功回调函数

        Args:
            client: MQTT 客户端实例
            userdata: 用户数据
            flags: 连接标志
            rc: 返回码（0 表示成功）
        """
        if rc == 0:
            logger.info(f'✓ 成功连接到 MQTT Broker: {self.broker_host}:{self.broker_port}')
            self.is_connected = True
        else:
            logger.error(f'✗ 连接失败，返回码: {rc}')
            self.is_connected = False

    def _on_disconnect(self, client, userdata, rc):
        """
        断开连接回调函数

        Args:
            client: MQTT 客户端实例
            userdata: 用户数据
            rc: 返回码
        """
        self.is_connected = False
        if rc != 0:
            logger.warning(f'意外断开连接，返回码: {rc}')
        else:
            logger.info('✓ 已断开与 Broker 的连接')

    def _on_publish(self, client, userdata, mid):
        """
        消息发布成功回调函数

        Args:
            client: MQTT 客户端实例
            userdata: 用户数据
            mid: 消息 ID
        """
        logger.debug(f'✓ 消息发布成功 (ID: {mid})')

    def _on_message(self, client, userdata, msg):
        """
        接收消息回调函数

        Args:
            client: MQTT 客户端实例
            userdata: 用户数据
            msg: 消息对象
        """
        topic = msg.topic
        payload = msg.payload.decode('utf-8')

        logger.info(f'📨 收到消息 [主题: {topic}]')
        logger.debug(f'   有效负载: {payload}')

        # 调用注册的主题回调函数
        if topic in self.message_callbacks:
            try:
                self.message_callbacks[topic](payload)
            except Exception as e:
                logger.error(f'处理消息时出错: {e}')

    def connect(self) -> bool:
        """
        连接到 MQTT Broker

        Returns:
            True 表示连接成功，False 表示失败
        """
        try:
            logger.info(f'正在连接到 MQTT Broker: {self.broker_host}:{self.broker_port}...')
            self.client.connect(
                self.broker_host,
                self.broker_port,
                keepalive=self.keepalive
            )
            # 启动网络循环
            self.client.loop_start()
            return True
        except Exception as e:
            logger.error(f'连接失败: {e}')
            return False

    def disconnect(self):
        """断开与 MQTT Broker 的连接"""
        logger.info('正在断开连接...')
        self.client.loop_stop()
        self.client.disconnect()

    def publish(self,
                topic: str,
                payload: str,
                qos: int = 1,
                retain: bool = False) -> bool:
        """
        发布消息到指定主题

        Args:
            topic: MQTT 主题
            payload: 消息有效负载
            qos: 服务质量（0, 1, 2）
            retain: 是否保留消息

        Returns:
            True 表示发布成功，False 表示失败
        """
        try:
            result = self.client.publish(
                topic,
                payload,
                qos=qos,
                retain=retain
            )

            if result.rc == mqtt.MQTT_ERR_SUCCESS:
                logger.info(f'📤 发布消息到主题 [{topic}]')
                return True
            else:
                logger.error(f'✗ 发布失败，错误码: {result.rc}')
                return False
        except Exception as e:
            logger.error(f'发布异常: {e}')
            return False

    def subscribe(self,
                  topic: str,
                  callback: Optional[Callable[[str], None]] = None,
                  qos: int = 1) -> bool:
        """
        订阅指定主题

        Args:
            topic: 要订阅的 MQTT 主题
            callback: 接收到消息时的回调函数
            qos: 服务质量（0, 1, 2）

        Returns:
            True 表示订阅成功，False 表示失败
        """
        try:
            # 如果提供了回调函数，保存它
            if callback:
                self.message_callbacks[topic] = callback

            result = self.client.subscribe(topic, qos=qos)

            if result[0] == mqtt.MQTT_ERR_SUCCESS:
                logger.info(f'📥 已订阅主题: [{topic}]')
                return True
            else:
                logger.error(f'✗ 订阅失败，错误码: {result[0]}')
                return False
        except Exception as e:
            logger.error(f'订阅异常: {e}')
            return False

    def unsubscribe(self, topic: str) -> bool:
        """
        取消订阅指定主题

        Args:
            topic: 要取消订阅的主题

        Returns:
            True 表示取消成功，False 表示失败
        """
        try:
            result = self.client.unsubscribe(topic)

            if result[0] == mqtt.MQTT_ERR_SUCCESS:
                logger.info(f'✓ 已取消订阅: [{topic}]')
                # 移除对应的回调函数
                if topic in self.message_callbacks:
                    del self.message_callbacks[topic]
                return True
            else:
                logger.error(f'✗ 取消订阅失败，错误码: {result[0]}')
                return False
        except Exception as e:
            logger.error(f'取消订阅异常: {e}')
            return False

    def is_online(self) -> bool:
        """
        检查客户端是否在线

        Returns:
            True 表示已连接，False 表示未连接
        """
        return self.is_connected
