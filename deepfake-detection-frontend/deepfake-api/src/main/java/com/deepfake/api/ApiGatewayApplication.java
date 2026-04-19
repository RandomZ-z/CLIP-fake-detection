package com.deepfake.api;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

/**
 * API网关服务启动类
 * 基于CLIP的伪脸检测系统前端API服务
 * 
 * @author Deepfake Detection Team
 * @version 1.0.0
 */
@SpringBootApplication
public class ApiGatewayApplication {

    /**
     * 应用程序入口方法
     * 
     * @param args 命令行参数
     */
    public static void main(String[] args) {
        SpringApplication.run(ApiGatewayApplication.class, args);
    }
}
