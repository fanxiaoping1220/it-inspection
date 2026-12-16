package cn.com.mengniu.inspect.vo;

import lombok.Data;

import java.util.List;

/**
 * 首页指标汇总。
 *
 * @author xingchen
 * @date 2026-12-13
 */
@Data
public class InspectSummaryVO {
    /** 巡检任务数 */
    private Integer taskCount;
    /** 最近一次任务 */
    private InspectTaskVO latest;
    /** 预警累计 */
    private Integer warnTotal;
    /** 异常累计 */
    private Integer errTotal;
    /** 分类汇总 */
    private List<InspectCategoryStatVO> categories;
}
