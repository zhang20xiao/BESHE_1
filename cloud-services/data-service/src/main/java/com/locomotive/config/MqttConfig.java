package com.locomotive.config;

import com.locomotive.service.mqtt.MqttMessageListener;
import lombok.extern.slf4j.Slf4j;
import org.eclipse.paho.client.mqttv3.MqttConnectOptions;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.integration.annotation.ServiceActivator;
import org.springframework.integration.core.MessageProducer;
import org.springframework.integration.mqtt.core.DefaultMqttPahoClientFactory;
import org.springframework.integration.mqtt.core.MqttPahoClientFactory;
import org.springframework.integration.mqtt.inbound.MqttPahoMessageDrivenChannelAdapter;
import org.springframework.integration.mqtt.support.DefaultPahoMessageConverter;
import org.springframework.messaging.MessageChannel;
import org.springframework.messaging.MessageHandler;
import org.springframework.integration.channel.DirectChannel;

/**
 * MQTT 配置类
 * 配置 MQTT 客户端连接和消息处理
 */
@Configuration
@Slf4j
public class MqttConfig {

    /**
     * 创建 MQTT 客户端工厂
     *
     * @param mqttProperties MQTT 配置属性
     * @return MQTT 客户端工厂
     */
    @Bean
    public MqttPahoClientFactory mqttClientFactory(MqttProperties mqttProperties) {
        log.info("初始化 MQTT 客户端工厂");

        DefaultMqttPahoClientFactory factory = new DefaultMqttPahoClientFactory();
        MqttConnectOptions options = new MqttConnectOptions();

        // 配置 Broker 地址
        String[] serverURIs = {
            String.format("tcp://%s:%d",
                    mqttProperties.getBroker().getHost(),
                    mqttProperties.getBroker().getPort())
        };
        options.setServerURIs(serverURIs);

        // 配置连接参数
        options.setUserName(null);  // 如果 Broker 不需要认证，设置为 null
        options.setPassword(null);
        options.setCleanSession(true);
        options.setAutomaticReconnect(mqttProperties.getClient().isAutoReconnect());
        options.setConnectionTimeout(mqttProperties.getClient().getConnectionTimeout());
        options.setKeepAliveInterval(mqttProperties.getClient().getKeepAlive());

        factory.setConnectionOptions(options);

        log.info("MQTT 客户端工厂配置完成: {}:{}",
                mqttProperties.getBroker().getHost(),
                mqttProperties.getBroker().getPort());

        return factory;
    }

    /**
     * 创建 MQTT 入站通道适配器
     *
     * @param mqttClientFactory MQTT 客户端工厂
     * @param mqttProperties MQTT 配置属性
     * @return 消息生产者
     */
    @Bean
    public MessageProducer inbound(
            MqttPahoClientFactory mqttClientFactory,
            MqttProperties mqttProperties) {

        log.info("配置 MQTT 入站适配器");

        // 创建入站消息驱动通道适配器
        MqttPahoMessageDrivenChannelAdapter adapter =
                new MqttPahoMessageDrivenChannelAdapter(
                        String.format("tcp://%s:%d",
                                mqttProperties.getBroker().getHost(),
                                mqttProperties.getBroker().getPort()),
                        mqttProperties.getClient().getId() + "-inbound",
                        mqttClientFactory,
                        // 订阅的主题
                        "machine/locomotive/+/sensors",
                        "machine/+/commands"
                );

        adapter.setCompletionTimeout(5000);
        adapter.setConverter(new DefaultPahoMessageConverter());
        adapter.setQos(1);  // QoS 级别为 1（至少一次）

        log.info("MQTT 入站适配器配置完成");

        return adapter;
    }

    /**
     * 创建消息通道
     * 用于连接入站适配器和消息处理器
     *
     * @return 消息通道
     */
    @Bean(name = "mqttInputChannel")
    public MessageChannel mqttInputChannel() {
        return new DirectChannel();
    }

    /**
     * 创建消息处理器
     *
     * @param mqttMessageListener MQTT 消息监听器
     * @return 消息处理器
     */
    @Bean
    @ServiceActivator(inputChannel = "mqttInputChannel")
    public MessageHandler mqttMessageHandler(MqttMessageListener mqttMessageListener) {
        log.info("配置 MQTT 消息处理器");
        return message -> {
            try {
                String topic = message.getHeaders().get("mqtt_receivedTopic", String.class);
                String payload = message.getPayload().toString();

                log.debug("处理 MQTT 消息 - 主题: {}, 负载: {}", topic, payload);

                // 调用消息监听器处理消息
                mqttMessageListener.handleMessage(topic, payload);
            } catch (Exception e) {
                log.error("处理 MQTT 消息时出错", e);
            }
        };
    }
}
