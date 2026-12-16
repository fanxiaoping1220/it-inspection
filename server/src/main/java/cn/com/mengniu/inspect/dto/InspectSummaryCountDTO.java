package cn.com.mengniu.inspect.dto;

import lombok.Data;

/**
 * 巡检任务汇总计数 DTO。
 *
 * @author xingchen
 * @date 2026-12-13
 */
@Data
public class InspectSummaryCountDTO {
    /** 巡检任务数 */
    private Integer taskCount;
    /** 预警累计 */
    private Integer warnTotal;
    /** 异常累计 */
    private Integer errTotal;
}
