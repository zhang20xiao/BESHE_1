package com.locomotive.service.mqtt;

import com.google.gson.Gson;
import com.google.gson.JsonSyntaxException;
import com.locomotive.entity.SensorData;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.messaging.simp.SimpMessagingTemplate;
import org.springframework.stereotype.Service;

/**
 * MQTT 消息监听器和处理服务
 * 接收来自边缘设备的数据，并通过 WebSocket 推送至前端
 */
@Service
@Slf4j
public class MqttMessageListener {

    /**
     * WebSocket 消息模板，用于向客户端推送消息
     */
    @Autowired
    private SimpMessagingTemplate messagingTemplate;

    /**
     * JSON 解析工具
     */
    private final Gson gson = new Gson();

    /**
     * 处理 MQTT 消息
     *
     * @param topic 消息主题
     * @param payload 消息有效负载（JSON 字符串）
     */
    public void handleMessage(String topic, String payload) {
        log.debug("接收到 MQTT 消息 - 主题: {}", topic);

        try {
            // 根据主题类型处理消息
            if (topic.contains("sensors")) {
                // 处理传感器数据
                handleSensorData(payload);
            } else if (topic.contains("commands")) {
                // 处理远程命令
                handleCommand(topic, payload);
            } else {
                log.warn("收到未知主题的消息: {}", topic);
            }
        } catch (Exception e) {
            log.error("处理 MQTT 消息时出错，主题: {}", topic, e);
        }
    }

    /**
     * 处理传感器数据
     * 解析 JSON 数据并通过 WebSocket 推送至前端
     *
     * @param payload 传感器数据 JSON 字符串
     */
    private void handleSensorData(String payload) {
        try {
            // 将 JSON 字符串解析为 SensorData 对象
            SensorData sensorData = gson.fromJson(payload, SensorData.class);

            if (sensorData == null) {
                log.error("传感器数据解析失败: {}", payload);
                return;
            }

            // 记录接收到的数据
            log.info(
                "📨 收到机车数据 [ID: {}] - 电压: {}V | 振动: {}mm/s | 温度: {}°C",
                sensorData.getMachineId(),
                sensorData.getVoltage(),
                sensorData.getVibration(),
                sensorData.getTemperature()
            );

            // 通过 WebSocket 推送数据到前端
            // 前端订阅 /topic/machine-data 接收此消息
            messagingTemplate.convertAndSend(
                    "/topic/machine-data",
                    sensorData
            );

            log.debug("✓ 数据已通过 WebSocket 推送到前端");

        } catch (JsonSyntaxException e) {
            log.error("JSON 解析错误: {}", payload, e);
        }
    }

    /**
     * 处理远程命令
     *
     * @param topic 命令主题
     * @param payload 命令有效负载
     */
    private void handleCommand(String topic, String payload) {
        log.info("处理远程命令 - 主题: {}, 有效负载: {}", topic, payload);
        // 这里可以添加处理远程命令的逻辑
    }
}
