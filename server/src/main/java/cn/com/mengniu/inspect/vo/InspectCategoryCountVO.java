package cn.com.mengniu.inspect.vo;

import lombok.Data;

/**
 * 任务分类计数 VO。
 *
 * @author xingchen
 * @date 2026-12-13
 */
@Data
public class InspectCategoryCountVO {
    /** 巡检分类（server/vm/service/device/system） */
    private String category;
    /** 总条数 */
    private Integer total;
    /** 正常数 */
    private Integer ok;
    /** 预警数 */
    private Integer warn;
    /** 异常数 */
    private Integer err;
}
