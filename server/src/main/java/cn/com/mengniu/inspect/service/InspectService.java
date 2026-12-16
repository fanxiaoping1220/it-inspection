package cn.com.mengniu.inspect.service;

import cn.com.mengniu.inspect.dto.InspectFactoryDTO;
import cn.com.mengniu.inspect.vo.InspectDetailVO;
import cn.com.mengniu.inspect.vo.InspectSummaryVO;
import cn.com.mengniu.inspect.vo.InspectTaskPageVO;

import java.util.List;

/**
 * 巡检报告查询/导出。
 *
 * @author xingchen
 * @date 2026-12-13
 */
public interface InspectService {

    /**
     * 查询子工厂列表。
     *
     * @return 子工厂列表
     */
    List<InspectFactoryDTO> factories();

    /**
     * 巡检任务分页。
     *
     * @param startDate   开始日期
     * @param endDate     结束日期
     * @param factoryCode 子工厂编码
     * @param result      巡检结果（异常/预警/正常）
     * @param page        当前页
     * @param limit       每页条数
     * @return 分页结果
     */
    InspectTaskPageVO page(String startDate, String endDate, String factoryCode,
                           String result, int page, int limit);

    /**
     * 首页指标汇总。
     *
     * @param startDate   开始日期
     * @param endDate     结束日期
     * @param factoryCode 子工厂编码
     * @param result      巡检结果（异常/预警/正常）
     * @return 汇总结果
     */
    InspectSummaryVO summary(String startDate, String endDate, String factoryCode, String result);

    /**
     * 巡检报告详情。
     *
     * @param taskNo 巡检任务号
     * @return 报告详情；任务不存在返回 null
     */
    InspectDetailVO detail(String taskNo);

    /**
     * 批量导出巡检报告（ZIP，内含每个任务一个 CSV）。
     *
     * @param taskNos 任务号列表
     * @return ZIP 字节流
     */
    byte[] export(List<String> taskNos);
}
