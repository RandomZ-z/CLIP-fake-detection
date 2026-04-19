package com.deepfake.api.dto;

import lombok.Builder;
import lombok.Data;

import java.time.LocalDateTime;

/**
 * 检测响应数据传输对象
 * 用于返回伪脸检测结果给前端
 * 
 * @author Deepfake Detection Team
 * @version 1.0.0
 */
@Data
@Builder
public class DetectResponseDTO {

    /**
     * 检测任务ID
     */
    private String taskId;

    /**
     * 检测结果：true-伪脸，false-真实人脸
     */
    private Boolean isFake;

    /**
     * 置信度分数 (0-1)
     */
    private Double confidence;

    /**
     * 检测结果描述
     */
    private String resultMessage;

    /**
     * 热力图Base64数据（可选）
     */
    private String heatmapBase64;

    /**
     * 原始图片Base64
     */
    private String originalImageBase64;

    /**
     * 检测状态：PENDING-待处理, PROCESSING-处理中, COMPLETED-完成, FAILED-失败
     */
    private String status;

    /**
     * 检测完成时间
     */
    private LocalDateTime detectTime;

    /**
     * 处理耗时（毫秒）
     */
    private Long processingTime;
}
