package cn.com.mengniu.inspect.dto;

import lombok.Data;

import java.util.List;

/**
 * 批量导出请求 DTO。
 *
 * @author xingchen
 * @date 2026-12-13
 */
@Data
public class InspectExportRequestDTO {
    /** 任务号列表 */
    private List<String> taskNos;
}
