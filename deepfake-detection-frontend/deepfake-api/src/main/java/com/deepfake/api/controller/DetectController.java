package com.deepfake.api.controller;

import com.deepfake.api.dto.ApiResponse;
import com.deepfake.api.dto.DetectRequestDTO;
import com.deepfake.api.dto.DetectResponseDTO;
import com.deepfake.api.service.DetectService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

import java.io.IOException;
import java.util.Base64;
import java.util.List;

/**
 * 伪脸检测控制器
 * 提供图片上传、检测、结果查询等RESTful API接口
 * 
 * @author Deepfake Detection Team
 * @version 1.0.0
 */
@Slf4j
@RestController
@RequestMapping("/api/v1/detect")
@RequiredArgsConstructor
@CrossOrigin(origins = "*") // 允许跨域，生产环境应配置具体域名
public class DetectController {

    private final DetectService detectService;

    /**
     * 上传图片进行伪脸检测
     * 
     * @param file 上传的图片文件
     * @return 检测任务响应
     */
    @PostMapping("/upload")
    public ApiResponse<DetectResponseDTO> uploadAndDetect(@RequestParam("file") MultipartFile file) {
        log.info("接收到图片上传请求，文件名: {}, 大小: {} bytes", file.getOriginalFilename(), file.getSize());
        
        try {
            // 验证文件类型
            String contentType = file.getContentType();
            if (contentType == null || !contentType.startsWith("image/")) {
                return ApiResponse.error(400, "请上传有效的图片文件");
            }
            
            // 读取文件并转换为Base64
            byte[] bytes = file.getBytes();
            String base64Image = Base64.getEncoder().encodeToString(bytes);
            
            // 构建检测请求
            DetectRequestDTO request = new DetectRequestDTO();
            request.setImageBase64(base64Image);
            request.setFileName(file.getOriginalFilename());
            
            // 调用检测服务
            DetectResponseDTO response = detectService.detect(request);
            return ApiResponse.success("检测任务已创建", response);
            
        } catch (IOException e) {
            log.error("文件读取失败", e);
            return ApiResponse.error("文件读取失败: " + e.getMessage());
        }
    }

    /**
     * 使用Base64编码图片进行检测
     * 
     * @param request 检测请求DTO
     * @return 检测任务响应
     */
    @PostMapping("/detect")
    public ApiResponse<DetectResponseDTO> detectByBase64(@RequestBody DetectRequestDTO request) {
        log.info("接收到Base64图片检测请求，文件名: {}", request.getFileName());
        
        if (request.getImageBase64() == null && request.getImageUrl() == null) {
            return ApiResponse.error(400, "请提供图片Base64数据或图片URL");
        }
        
        DetectResponseDTO response = detectService.detect(request);
        return ApiResponse.success("检测任务已创建", response);
    }

    /**
     * 查询检测结果
     * 
     * @param taskId 检测任务ID
     * @return 检测结果
     */
    @GetMapping("/result/{taskId}")
    public ApiResponse<DetectResponseDTO> getResult(@PathVariable String taskId) {
        log.info("查询检测结果，任务ID: {}", taskId);
        
        DetectResponseDTO response = detectService.getResult(taskId);
        if (response == null) {
            return ApiResponse.error(404, "未找到该检测任务");
        }
        
        return ApiResponse.success(response);
    }

    /**
     * 获取检测历史记录
     * 
     * @param page 页码
     * @param size 每页大小
     * @return 历史记录列表
     */
    @GetMapping("/history")
    public ApiResponse<List<DetectResponseDTO>> getHistory(
            @RequestParam(defaultValue = "0") int page,
            @RequestParam(defaultValue = "10") int size) {
        log.info("查询检测历史，页码: {}, 每页大小: {}", page, size);
        
        List<DetectResponseDTO> history = detectService.getHistory(page, size);
        return ApiResponse.success(history);
    }

    /**
     * 取消检测任务
     * 
     * @param taskId 任务ID
     * @return 操作结果
     */
    @PostMapping("/cancel/{taskId}")
    public ApiResponse<String> cancelTask(@PathVariable String taskId) {
        log.info("取消检测任务，任务ID: {}", taskId);
        
        boolean cancelled = detectService.cancelTask(taskId);
        if (cancelled) {
            return ApiResponse.success("任务已取消", null);
        } else {
            return ApiResponse.error(400, "无法取消该任务，可能已完成或不存在");
        }
    }
}
