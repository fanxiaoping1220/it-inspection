package cn.com.mengniu.inspect.dao;

import cn.com.mengniu.inspect.dto.InspectCategoryCountDTO;
import cn.com.mengniu.inspect.dto.InspectCategoryStatDTO;
import cn.com.mengniu.inspect.dto.InspectExportItemDTO;
import cn.com.mengniu.inspect.entity.InspectItem;
import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;

import java.util.List;

/**
 * 巡检结果 Mapper。
 * 使用平台主数据源（dpp_sys），由 MyBatis-Plus 自动扫描。
 *
 * @author xingchen
 * @date 2026-12-13
 */
@Mapper
public interface InspectItemDao extends BaseMapper<InspectItem> {

    /**
     * 分类汇总。
     *
     * @param startDate   开始日期
     * @param endDate     结束日期
     * @param factoryCode 子工厂编码
     * @param result      巡检结果（err/warn/ok）
     * @return 分类汇总
     */
    List<InspectCategoryStatDTO> summaryCategories(@Param("startDate") String startDate,
                                                   @Param("endDate") String endDate,
                                                   @Param("factoryCode") String factoryCode,
                                                   @Param("result") String result);

    /**
     * 任务分类计数。
     *
     * @param taskIds 任务 ID 列表
     * @return 分类计数
     */
    List<InspectCategoryCountDTO> categoryCounts(@Param("taskIds") List<Long> taskIds);

    /**
     * 按任务号批量查明细（导出）。
     *
     * @param taskNos 任务号列表
     * @return 明细列表
     */
    List<InspectExportItemDTO> listByTaskNos(@Param("taskNos") List<String> taskNos);
}
