package cn.com.mengniu.inspect.dto;

import lombok.Data;

/**
 * 任务分类计数 DTO。
 *
 * @author xingchen
 * @date 2026-12-13
 */
@Data
public class InspectCategoryCountDTO {
    /** 任务 ID */
    private Long taskId;
    /** 巡检分类（server/vm/service/device/system） */
    private String category;
    /** 总条数 */
    private Integer total;
    /** 正常数 */
    private Integer okCount;
    /** 预警数 */
    private Integer warnCount;
    /** 异常数 */
    private Integer errCount;
}
