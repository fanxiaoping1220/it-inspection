package cn.com.mengniu.inspect.vo;

import lombok.Data;

import java.util.List;

/**
 * 巡检报告详情。
 *
 * @author xingchen
 * @date 2026-12-13
 */
@Data
public class InspectDetailVO {
    /** 巡检任务 */
    private InspectTaskVO task;
    /** 分类明细 */
    private List<InspectSectionVO> sections;
    /** 处置建议 */
    private List<InspectAdviceVO> advice;
}
