package cn.com.mengniu.inspect.dto;

import lombok.Data;

/**
 * 导出明细 DTO。
 *
 * @author xingchen
 * @date 2026-12-13
 */
@Data
public class InspectExportItemDTO {
    /** 巡检任务号 */
    private String taskNo;
    /** 巡检分类（server/vm/service/device/system） */
    private String category;
    /** 巡检对象名称 */
    private String objectName;
    /** 巡检项名称 */
    private String itemName;
    /** 阈值展示 */
    private String thresholdValue;
    /** 实测值 */
    private String actualValue;
    /** 巡检结论（ok/warn/err） */
    private String status;
    /** 说明/建议 */
    private String note;
    /** 所在服务器名称 */
    private String serverName;
    /** 所在服务器 IP */
    private String serverIp;
    /** 所在虚拟机 */
    private String vmName;
}
