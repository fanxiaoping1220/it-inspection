package cn.com.mengniu.inspect.dao;

import cn.com.mengniu.inspect.dto.InspectFactoryDTO;
import cn.com.mengniu.inspect.dto.InspectSummaryCountDTO;
import cn.com.mengniu.inspect.entity.InspectTask;
import cn.com.mengniu.inspect.vo.InspectTaskVO;
import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.baomidou.mybatisplus.core.metadata.IPage;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;

import java.util.List;

/**
 * 巡检任务 Mapper。
 * 使用平台主数据源（dpp_sys），由 MyBatis-Plus 自动扫描。
 *
 * @author xingchen
 * @date 2026-12-13
 */
@Mapper
public interface InspectTaskDao extends BaseMapper<InspectTask> {

    /**
     * 子工厂列表。
     *
     * @return 子工厂列表
     */
    List<InspectFactoryDTO> listFactories();

    /**
     * 巡检任务分页。
     *
     * @param page        分页参数
     * @param startDate   开始日期
     * @param endDate     结束日期
     * @param factoryCode 子工厂编码
     * @param result      巡检结果（err/warn/ok）
     * @return 分页结果
     */
    IPage<InspectTaskVO> pageTasks(IPage<InspectTaskVO> page,
                                   @Param("startDate") String startDate,
                                   @Param("endDate") String endDate,
                                   @Param("factoryCode") String factoryCode,
                                   @Param("result") String result);

    /**
     * 汇总计数。
     *
     * @param startDate   开始日期
     * @param endDate     结束日期
     * @param factoryCode 子工厂编码
     * @param result      巡检结果（err/warn/ok）
     * @return 汇总计数
     */
    InspectSummaryCountDTO summary(@Param("startDate") String startDate,
                                   @Param("endDate") String endDate,
                                   @Param("factoryCode") String factoryCode,
                                   @Param("result") String result);

    /**
     * 最近一次任务。
     *
     * @param startDate   开始日期
     * @param endDate     结束日期
     * @param factoryCode 子工厂编码
     * @param result      巡检结果（err/warn/ok）
     * @return 最近一次任务
     */
    InspectTaskVO latestTask(@Param("startDate") String startDate,
                             @Param("endDate") String endDate,
                             @Param("factoryCode") String factoryCode,
                             @Param("result") String result);

    /**
     * 按任务号查任务。
     *
     * @param taskNo 任务号
     * @return 任务
     */
    InspectTaskVO selectByTaskNo(@Param("taskNo") String taskNo);

    /**
     * 按任务号批量查任务（导出）。
     *
     * @param taskNos 任务号列表
     * @return 任务列表
     */
    List<InspectTaskVO> listTasksByNos(@Param("taskNos") List<String> taskNos);
}
