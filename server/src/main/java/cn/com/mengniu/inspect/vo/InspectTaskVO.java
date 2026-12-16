package cn.com.mengniu.inspect.vo;

import lombok.Data;

import java.util.List;

/**
 * 巡检任务。
 *
 * @author xingchen
 * @date 2026-12-13
 */
@Data
public class InspectTaskVO {
    /** 主键 */
    private Long id;
    /** 基地编码 */
    private String siteCode;
    /** 基地名称 */
    private String siteName;
    /** 子工厂编码 */
    private String factoryCode;
    /** 子工厂名称 */
    private String factoryName;
    /** 巡检任务号 */
    private String taskNo;
    /** 巡检时间 */
    private String inspectTime;
    /** 巡检对象总数 */
    private Integer totalCount;
    /** 正常数 */
    private Integer okCount;
    /** 预警数 */
    private Integer warnCount;
    /** 异常数 */
    private Integer errCount;
    /** 钉钉推送状态（PENDING/SUCCESS/FAIL） */
    private String pushStatus;
    /** 钉钉推送失败原因 */
    private String pushError;
    /** 钉钉推送完成时间 */
    private String pushTime;

    /** 分类计数 */
    private List<InspectCategoryCountVO> categoryStats;
}
