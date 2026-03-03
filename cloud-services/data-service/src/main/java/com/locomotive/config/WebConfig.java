package com.locomotive.config;

import lombok.extern.slf4j.Slf4j;
import org.springframework.context.annotation.Configuration;
import org.springframework.web.servlet.config.annotation.CorsRegistry;
import org.springframework.web.servlet.config.annotation.WebMvcConfigurer;

/**
 * Web 配置类
 * 配置 CORS 跨域资源共享
 */
@Configuration
@Slf4j
public class WebConfig implements WebMvcConfigurer {

    /**
     * 配置 CORS 跨域请求
     *
     * @param registry CORS 配置注册表
     */
    @Override
    public void addCorsMappings(CorsRegistry registry) {
        log.info("配置 CORS 跨域请求");

        registry.addMapping("/**")
                // 允许所有源（开发环境）
                .allowedOrigins("*")
                // 允许所有 HTTP 方法
                .allowedMethods("GET", "POST", "PUT", "DELETE", "OPTIONS")
                // 允许所有请求头
                .allowedHeaders("*")
                // 允许携带认证信息
                .allowCredentials(false)
                // 预检请求缓存时间（秒）
                .maxAge(3600);
    }
}
