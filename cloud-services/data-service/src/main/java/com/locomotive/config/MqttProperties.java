package com.locomotive.config;

import lombok.Getter;
import lombok.Setter;
import org.springframework.boot.context.properties.ConfigurationProperties;
import org.springframework.stereotype.Component;

/**
 * MQTT 配置属性类
 * 从 application.yml 中读取 MQTT 相关配置
 */
@Component
@ConfigurationProperties(prefix = "mqtt")
@Getter
@Setter
public class MqttProperties {

    /**
     * Broker 配置
     */
    private Broker broker = new Broker();

    /**
     * 客户端配置
     */
    private Client client = new Client();

    /**
     * Broker 内部类
     */
    @Getter
    @Setter
    public static class Broker {
        // MQTT Broker 地址
        private String host = "localhost";
        // MQTT Broker 端口
        private int port = 1883;
    }

    /**
     * 客户端配置内部类
     */
    @Getter
    @Setter
    public static class Client {
        // 客户端 ID
        private String id = "cloud-client";
        // 连接超时时间
        private int connectionTimeout = 10;
        // 心跳保活时间
        private int keepAlive = 60;
        // 自动重连
        private boolean autoReconnect = true;
    }
}
