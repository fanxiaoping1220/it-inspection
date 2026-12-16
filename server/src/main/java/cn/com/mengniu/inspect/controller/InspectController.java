package cn.com.mengniu.inspect.controller;

import cn.com.mengniu.inspect.common.R;
import cn.com.mengniu.inspect.dto.InspectExportRequestDTO;
import cn.com.mengniu.inspect.service.InspectService;
import cn.com.mengniu.inspect.vo.InspectDetailVO;
import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import jakarta.annotation.Resource;
import java.util.ArrayList;
import java.util.List;

/**
 * IT 系统自动巡检报告接口。
 * 同时挂 /inspect 与 /api/inspect，兼容带/不带 api 前缀的网关。
 *
 * @author xingchen
 * @date 2026-12-13
 */
@RestController
@RequestMapping({"/inspect", "/api/inspect"})
public class InspectController {

    /** 默认分页大小 */
    private static final int DEFAULT_PAGE_SIZE = 10;

    /** 分页大小上限 */
    private static final int MAX_PAGE_SIZE = 100;

    /** 批量导出上限（任务数） */
    private static final int MAX_EXPORT = 500;

    /** 巡检服务 */
    @Resource
    private InspectService inspectService;

    /** JSON 序列化 */
    @Resource
    private ObjectMapper objectMapper;

    /**
     * 子工厂列表。
     *
     * @return 子工厂列表
     */
    @GetMapping("/factory/list")
    public R factories() {
        return R.ok().put("data", inspectService.factories());
    }

    /**
     * 巡检任务分页。
     *
     * @param startDate   开始日期
     * @param endDate     结束日期
     * @param factoryCode 子工厂编码
     * @param result      巡检结果
     * @param page        当前页
     * @param limit       每页条数
     * @return 分页结果
     */
    @GetMapping("/task/page")
    public R page(@RequestParam(required = false) String startDate,
                  @RequestParam(required = false) String endDate,
                  @RequestParam(required = false) String factoryCode,
                  @RequestParam(required = false) String result,
                  @RequestParam(defaultValue = "1") int page,
                  @RequestParam(required = false) Integer limit) {
        int size = limit == null ? DEFAULT_PAGE_SIZE : limit;
        size = Math.max(1, Math.min(size, MAX_PAGE_SIZE));
        int currentPage = Math.max(1, page);
        return R.ok().put("data", inspectService.page(startDate, endDate, factoryCode, result, currentPage, size));
    }

    /**
     * 首页指标汇总。
     *
     * @param startDate   开始日期
     * @param endDate     结束日期
     * @param factoryCode 子工厂编码
     * @param result      巡检结果
     * @return 汇总结果
     */
    @GetMapping("/task/summary")
    public R summary(@RequestParam(required = false) String startDate,
                     @RequestParam(required = false) String endDate,
                     @RequestParam(required = false) String factoryCode,
                     @RequestParam(required = false) String result) {
        return R.ok().put("data", inspectService.summary(startDate, endDate, factoryCode, result));
    }

    /**
     * 巡检报告详情。
     *
     * @param taskNo 任务号
     * @return 报告详情
     */
    @GetMapping("/task/detail")
    public R detail(@RequestParam String taskNo) {
        InspectDetailVO detail = inspectService.detail(taskNo);
        if (detail == null) {
            return R.error("巡检任务不存在：" + taskNo);
        }
        return R.ok().put("data", detail);
    }

    /**
     * 批量导出巡检报告。
     *
     * @param request 导出请求
     * @return ZIP 文件
     */
    @PostMapping("/task/export")
    public ResponseEntity<byte[]> export(@RequestBody InspectExportRequestDTO request) {
        List<String> taskNos = request.getTaskNos() == null
                ? new ArrayList<>() : request.getTaskNos();
        if (taskNos.size() > MAX_EXPORT) {
            return jsonError("单次最多导出 " + MAX_EXPORT + " 个任务");
        }
        try {
            byte[] data = inspectService.export(taskNos);
            return ResponseEntity.ok()
                    .header(HttpHeaders.CONTENT_DISPOSITION, "attachment; filename=inspect-reports.zip")
                    .contentType(MediaType.parseMediaType("application/zip"))
                    .body(data);
        } catch (Exception e) {
            return jsonError(e.getMessage());
        }
    }

    /**
     * 返回 JSON 错误响应。
     *
     * @param message 错误信息
     * @return 400 响应
     */
    private ResponseEntity<byte[]> jsonError(String message) {
        try {
            return ResponseEntity.badRequest()
                    .contentType(MediaType.APPLICATION_JSON)
                    .body(objectMapper.writeValueAsBytes(R.error(message)));
        } catch (JsonProcessingException e) {
            return ResponseEntity.badRequest().contentType(MediaType.APPLICATION_JSON).build();
        }
    }
}
