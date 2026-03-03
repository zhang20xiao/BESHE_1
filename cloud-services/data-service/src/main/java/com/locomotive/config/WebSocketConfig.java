package com.locomotive.config;

import lombok.extern.slf4j.Slf4j;
import org.springframework.context.annotation.Configuration;
import org.springframework.messaging.simp.config.MessageBrokerRegistry;
import org.springframework.web.socket.config.annotation.EnableWebSocketMessageBroker;
import org.springframework.web.socket.config.annotation.StompEndpointRegistry;
import org.springframework.web.socket.config.annotation.WebSocketMessageBrokerConfigurer;

/**
 * WebSocket 配置类
 * 配置 WebSocket 连接端点和消息代理
 */
@Configuration
@EnableWebSocketMessageBroker
@Slf4j
public class WebSocketConfig implements WebSocketMessageBrokerConfigurer {

    /**
     * 配置消息代理
     * 使用 SimpleBroker 作为内存消息代理
     *
     * @param config 消息代理配置
     */
    @Override
    public void configureMessageBroker(MessageBrokerRegistry config) {
        log.info("配置 WebSocket 消息代理");

        // 启用简单消息代理，并设置消息前缀
        config.enableSimpleBroker("/topic");

        // 设置应用消息前缀（用于 @MessageMapping）
        config.setApplicationDestinationPrefixes("/app");
    }

    /**
     * 配置 WebSocket 端点
     *
     * @param registry STOMP 端点注册表
     */
    @Override
    public void registerStompEndpoints(StompEndpointRegistry registry) {
        log.info("注册 WebSocket STOMP 端点");

        // 注册 WebSocket 端点
        registry.addEndpoint("/ws/machine-data")
                // 允许所有源访问
                .setAllowedOrigins("*")
                // 添加 SockJS 后备选项（对于不支持 WebSocket 的浏览器）
                .withSockJS();

        log.info("WebSocket 端点已注册: /ws/machine-data");
    }
}
