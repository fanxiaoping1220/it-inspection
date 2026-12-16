package cn.com.mengniu.inspect.vo;

import lombok.Data;

/**
 * 结论与处置建议。
 *
 * @author xingchen
 * @date 2026-12-13
 */
@Data
public class InspectAdviceVO {
    /** 级别（异常/预警） */
    private String level;
    /** 巡检对象名称 */
    private String objectName;
    /** 问题描述 */
    private String problem;
    /** 建议动作 */
    private String action;
}
