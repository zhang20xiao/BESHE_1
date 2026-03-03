package com.locomotive;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import lombok.extern.slf4j.Slf4j;

/**
 * 数据服务应用主类
 * Spring Boot 应用程序入口
 */
@SpringBootApplication
@Slf4j
public class DataServiceApplication {

    public static void main(String[] args) {
        log.info("=========================================");
        log.info("🚂 机车检修数字孪生系统 - 云端数据服务启动");
        log.info("=========================================");

        SpringApplication.run(DataServiceApplication.class, args);

        log.info("✓ 数据服务启动成功");
        log.info("  - WebSocket 端点: ws://localhost:8080/api/ws/machine-data");
        log.info("  - 健康检查: http://localhost:8080/api/health");
        log.info("=========================================");
    }
}
