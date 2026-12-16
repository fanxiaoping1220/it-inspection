package cn.com.mengniu.inspect.vo;

import lombok.Data;

import java.util.List;

/**
 * 巡检任务分页 VO。
 *
 * @author xingchen
 * @date 2026-12-13
 */
@Data
public class InspectTaskPageVO {
    /** 当前页数据 */
    private List<InspectTaskVO> list;
    /** 总条数 */
    private Long total;
    /** 当前页 */
    private Integer page;
    /** 每页条数 */
    private Integer limit;
}
