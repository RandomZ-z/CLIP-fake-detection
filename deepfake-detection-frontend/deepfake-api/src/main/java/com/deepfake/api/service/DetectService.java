package com.deepfake.api.service;

import com.deepfake.api.dto.DetectRequestDTO;
import com.deepfake.api.dto.DetectResponseDTO;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;

import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;

/**
 * 伪脸检测服务
 * 处理检测任务的分发、状态管理和结果查询
 * 
 * @author Deepfake Detection Team
 * @version 1.0.0
 */
@Slf4j
@Service
public class DetectService {

    /**
     * 模拟任务存储，实际项目中应使用Redis或数据库
     */
    private final Map<String, DetectResponseDTO> taskStore = new ConcurrentHashMap<>();

    /**
     * 创建检测任务
     * 
     * @param request 检测请求
     * @return 检测响应（包含任务ID和初始状态）
     */
    public DetectResponseDTO detect(DetectRequestDTO request) {
        // 生成任务ID
        String taskId = UUID.randomUUID().toString().replace("-", "");
        
        // 创建任务响应
        DetectResponseDTO response = DetectResponseDTO.builder()
                .taskId(taskId)
                .status("PENDING")
                .originalImageBase64(request.getImageBase64())
                .detectTime(LocalDateTime.now())
                .build();
        
        // 存储任务
        taskStore.put(taskId, response);
        
        log.info("创建检测任务，任务ID: {}, 文件名: {}", taskId, request.getFileName());
        
        // 异步执行检测（实际项目中应使用消息队列或线程池）
        simulateDetection(taskId, request);
        
        return response;
    }

    /**
     * 获取检测结果
     * 
     * @param taskId 任务ID
     * @return 检测结果，不存在返回null
     */
    public DetectResponseDTO getResult(String taskId) {
        return taskStore.get(taskId);
    }

    /**
     * 获取检测历史
     * 
     * @param page 页码
     * @param size 每页大小
     * @return 历史记录列表
     */
    public List<DetectResponseDTO> getHistory(int page, int size) {
        List<DetectResponseDTO> allTasks = new ArrayList<>(taskStore.values());
        
        // 按时间倒序排序
        allTasks.sort((a, b) -> b.getDetectTime().compareTo(a.getDetectTime()));
        
        // 分页
        int fromIndex = page * size;
        int toIndex = Math.min(fromIndex + size, allTasks.size());
        
        if (fromIndex >= allTasks.size()) {
            return new ArrayList<>();
        }
        
        return allTasks.subList(fromIndex, toIndex);
    }

    /**
     * 取消检测任务
     * 
     * @param taskId 任务ID
     * @return 是否取消成功
     */
    public boolean cancelTask(String taskId) {
        DetectResponseDTO task = taskStore.get(taskId);
        if (task == null) {
            return false;
        }
        
        // 只有待处理或处理中的任务可以取消
        if ("PENDING".equals(task.getStatus()) || "PROCESSING".equals(task.getStatus())) {
            task.setStatus("CANCELLED");
            return true;
        }
        
        return false;
    }

    /**
     * 模拟检测过程（实际项目中应调用Python后端服务）
     * 
     * @param taskId 任务ID
     * @param request 检测请求
     */
    private void simulateDetection(String taskId, DetectRequestDTO request) {
        new Thread(() -> {
            try {
                DetectResponseDTO task = taskStore.get(taskId);
                
                // 模拟处理延迟
                Thread.sleep(2000);
                
                // 更新为处理中状态
                task.setStatus("PROCESSING");
                log.info("任务处理中，任务ID: {}", taskId);
                
                // 模拟检测耗时
                Thread.sleep(3000);
                
                // 模拟检测结果（实际项目中应调用CLIP模型）
                boolean isFake = Math.random() > 0.5;
                double confidence = 0.6 + Math.random() * 0.35;
                
                task.setIsFake(isFake);
                task.setConfidence(confidence);
                task.setResultMessage(isFake ? "检测到疑似伪造人脸" : "检测到真实人脸");
                task.setStatus("COMPLETED");
                task.setProcessingTime(5000L);
                
                // 模拟热力图（实际项目中应生成真实热力图）
                if (Boolean.TRUE.equals(request.getReturnHeatmap()) && isFake) {
                    task.setHeatmapBase64(generateMockHeatmap());
                }
                
                log.info("任务完成，任务ID: {}, 结果: {}, 置信度: {}", 
                        taskId, isFake ? "伪脸" : "真实", confidence);
                
            } catch (InterruptedException e) {
                log.error("检测任务中断，任务ID: {}", taskId, e);
                Thread.currentThread().interrupt();
            }
        }).start();
    }

    /**
     * 生成模拟热力图（实际项目中应删除此方法）
     * 
     * @return 模拟热力图Base64
     */
    private String generateMockHeatmap() {
        // 返回一个1x1像素的透明PNG图片作为占位符
        return "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==";
    }
}
