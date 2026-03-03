package com.locomotive.controller;

import lombok.extern.slf4j.Slf4j;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import java.util.HashMap;
import java.util.Map;

/**
 * 健康检查控制器
 * 提供 API 端点用于健康检查和服务状态查询
 */
@RestController
@RequestMapping("/health")
@Slf4j
public class HealthController {

    /**
     * 健康检查端点
     *
     * @return 服务状态信息
     */
    @GetMapping
    public Map<String, Object> health() {
        log.info("执行健康检查");

        Map<String, Object> response = new HashMap<>();
        response.put("status", "UP");
        response.put("service", "data-service");
        response.put("timestamp", System.currentTimeMillis());

        return response;
    }

    /**
     * 获取服务信息
     *
     * @return 服务详细信息
     */
    @GetMapping("/info")
    public Map<String, Object> info() {
        log.info("获取服务信息");

        Map<String, Object> response = new HashMap<>();
        response.put("service_name", "机车数据服务");
        response.put("version", "1.0.0");
        response.put("description", "数字孪生系统的数据接收与实时推送服务");
        response.put("features", new String[]{
                "MQTT 数据接收",
                "WebSocket 实时推送",
                "传感器数据处理"
        });

        return response;
    }
}
