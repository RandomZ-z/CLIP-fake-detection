package com.deepfake.api.dto;

import lombok.Data;

/**
 * 检测请求数据传输对象
 * 用于接收前端上传的图片检测请求
 * 
 * @author Deepfake Detection Team
 * @version 1.0.0
 */
@Data
public class DetectRequestDTO {

    /**
     * 图片Base64编码数据
     */
    private String imageBase64;

    /**
     * 图片URL地址（可选，与base64二选一）
     */
    private String imageUrl;

    /**
     * 文件名
     */
    private String fileName;

    /**
     * 检测模型类型（可选，默认使用CLIP）
     */
    private String modelType = "CLIP";

    /**
     * 是否返回热力图
     */
    private Boolean returnHeatmap = true;
}
