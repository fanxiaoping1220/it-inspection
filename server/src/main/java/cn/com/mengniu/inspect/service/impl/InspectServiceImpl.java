package cn.com.mengniu.inspect.service.impl;

import cn.com.mengniu.inspect.dao.InspectItemDao;
import cn.com.mengniu.inspect.dao.InspectTaskDao;
import cn.com.mengniu.inspect.dto.InspectCategoryCountDTO;
import cn.com.mengniu.inspect.dto.InspectCategoryStatDTO;
import cn.com.mengniu.inspect.dto.InspectExportItemDTO;
import cn.com.mengniu.inspect.dto.InspectFactoryDTO;
import cn.com.mengniu.inspect.dto.InspectSummaryCountDTO;
import cn.com.mengniu.inspect.enu.InspectCategory;
import cn.com.mengniu.inspect.enu.InspectStatus;
import cn.com.mengniu.inspect.entity.InspectItem;
import cn.com.mengniu.inspect.service.InspectService;
import cn.com.mengniu.inspect.vo.InspectAdviceVO;
import cn.com.mengniu.inspect.vo.InspectCategoryCountVO;
import cn.com.mengniu.inspect.vo.InspectCategoryStatVO;
import cn.com.mengniu.inspect.vo.InspectDetailVO;
import cn.com.mengniu.inspect.vo.InspectItemVO;
import cn.com.mengniu.inspect.vo.InspectSectionVO;
import cn.com.mengniu.inspect.vo.InspectSummaryVO;
import cn.com.mengniu.inspect.vo.InspectTaskPageVO;
import cn.com.mengniu.inspect.vo.InspectTaskVO;
import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.core.metadata.IPage;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import org.springframework.stereotype.Service;

import jakarta.annotation.Resource;
import java.io.ByteArrayOutputStream;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.zip.ZipEntry;
import java.util.zip.ZipOutputStream;

/**
 * 巡检报告查询/导出实现。
 *
 * @author xingchen
 * @date 2026-12-13
 */
@Service
public class InspectServiceImpl implements InspectService {

    /** 巡检任务 Mapper */
    @Resource
    private InspectTaskDao taskDao;

    /** 巡检结果 Mapper */
    @Resource
    private InspectItemDao itemDao;

    @Override
    public List<InspectFactoryDTO> factories() {
        return taskDao.listFactories();
    }

    @Override
    public InspectTaskPageVO page(String startDate, String endDate, String factoryCode,
                                  String result, int page, int limit) {
        IPage<InspectTaskVO> resultPage = taskDao.pageTasks(
                new Page<>(page, limit), startDate, endDate, factoryCode,
                InspectStatus.codeOfLabel(result));
        List<InspectTaskVO> list = resultPage.getRecords();
        fillCategoryStats(list);

        InspectTaskPageVO vo = new InspectTaskPageVO();
        vo.setList(list);
        vo.setTotal(resultPage.getTotal());
        vo.setPage(page);
        vo.setLimit(limit);
        return vo;
    }

    @Override
    public InspectSummaryVO summary(String startDate, String endDate, String factoryCode, String result) {
        String resultCode = InspectStatus.codeOfLabel(result);
        InspectSummaryCountDTO sums = taskDao.summary(startDate, endDate, factoryCode, resultCode);

        InspectSummaryVO vo = new InspectSummaryVO();
        vo.setTaskCount(sums == null ? 0 : sums.getTaskCount());
        vo.setWarnTotal(sums == null ? 0 : sums.getWarnTotal());
        vo.setErrTotal(sums == null ? 0 : sums.getErrTotal());
        vo.setLatest(taskDao.latestTask(startDate, endDate, factoryCode, resultCode));

        List<InspectCategoryStatDTO> raw = itemDao.summaryCategories(
                startDate, endDate, factoryCode, resultCode);
        List<InspectCategoryStatVO> categories = new ArrayList<>();
        for (InspectCategoryStatDTO dto : raw) {
            InspectCategoryStatVO voCategory = new InspectCategoryStatVO();
            voCategory.setCategory(dto.getCategory());
            voCategory.setName(InspectCategory.nameOf(dto.getCategory()));
            voCategory.setTotal(dto.getTotal());
            voCategory.setOk(dto.getOkCount());
            voCategory.setWarn(dto.getWarnCount());
            voCategory.setErr(dto.getErrCount());
            categories.add(voCategory);
        }
        categories.sort(Comparator.comparingInt(c -> InspectCategory.orderOf(c.getCategory())));
        vo.setCategories(categories);
        return vo;
    }

    @Override
    public InspectDetailVO detail(String taskNo) {
        InspectTaskVO task = taskDao.selectByTaskNo(taskNo);
        if (task == null) {
            return null;
        }

        List<InspectItem> itemDOList = itemDao.selectList(
                new LambdaQueryWrapper<InspectItem>()
                        .eq(InspectItem::getTaskId, task.getId())
                        .orderByAsc(InspectItem::getSortNo)
                        .orderByAsc(InspectItem::getId));
        List<InspectItemVO> items = new ArrayList<>();
        for (InspectItem itemDO : itemDOList) {
            items.add(toItemVO(itemDO));
        }

        Map<String, InspectSectionVO> sections = new LinkedHashMap<>();
        for (InspectCategory category : InspectCategory.values()) {
            InspectSectionVO sec = new InspectSectionVO();
            sec.setKey(category.getCode());
            sec.setName(category.getName());
            sec.setDesc(category.getDesc());
            sec.setItems(new ArrayList<>());
            sections.put(category.getCode(), sec);
        }
        for (InspectItemVO item : items) {
            InspectSectionVO sec = sections.get(item.getCategory());
            if (sec == null) {
                sec = new InspectSectionVO();
                sec.setKey(item.getCategory());
                sec.setName(item.getCategory());
                sec.setItems(new ArrayList<>());
                sections.put(item.getCategory(), sec);
            }
            sec.getItems().add(item);
        }

        InspectDetailVO detail = new InspectDetailVO();
        detail.setTask(task);
        detail.setSections(new ArrayList<>());
        for (InspectSectionVO sec : sections.values()) {
            if (!sec.getItems().isEmpty()) {
                detail.getSections().add(sec);
            }
        }
        detail.setAdvice(buildAdvice(items));
        return detail;
    }

    @Override
    public byte[] export(List<String> taskNos) {
        if (taskNos == null || taskNos.isEmpty()) {
            throw new IllegalArgumentException("请先勾选要导出的巡检任务");
        }
        List<InspectTaskVO> tasks = taskDao.listTasksByNos(taskNos);
        List<InspectExportItemDTO> rows = itemDao.listByTaskNos(taskNos);

        Map<String, List<InspectExportItemDTO>> byTask = new LinkedHashMap<>();
        for (InspectTaskVO task : tasks) {
            byTask.put(task.getTaskNo(), new ArrayList<>());
        }
        for (InspectExportItemDTO row : rows) {
            List<InspectExportItemDTO> list = byTask.get(row.getTaskNo());
            if (list != null) {
                list.add(row);
            }
        }

        ByteArrayOutputStream out = new ByteArrayOutputStream();
        try (ZipOutputStream zip = new ZipOutputStream(out, StandardCharsets.UTF_8)) {
            for (InspectTaskVO task : tasks) {
                String csv = csvOf(task, byTask.get(task.getTaskNo()));
                zip.putNextEntry(new ZipEntry("巡检报告_" + task.getTaskNo() + ".csv"));
                zip.write(csv.getBytes(StandardCharsets.UTF_8));
                zip.closeEntry();
            }
        } catch (Exception e) {
            throw new RuntimeException("导出 ZIP 失败：" + e.getMessage(), e);
        }
        return out.toByteArray();
    }

    // ---------------- 内部 ----------------

    /**
     * 填充任务分类计数。
     *
     * @param list 任务列表
     */
    private void fillCategoryStats(List<InspectTaskVO> list) {
        if (list == null || list.isEmpty()) {
            return;
        }
        List<Long> ids = new ArrayList<>();
        for (InspectTaskVO task : list) {
            ids.add(task.getId());
        }
        List<InspectCategoryCountDTO> rows = itemDao.categoryCounts(ids);
        Map<Long, List<InspectCategoryCountVO>> byTask = new HashMap<>();
        for (InspectCategoryCountDTO dto : rows) {
            InspectCategoryCountVO vo = new InspectCategoryCountVO();
            vo.setCategory(dto.getCategory());
            vo.setTotal(dto.getTotal());
            vo.setOk(dto.getOkCount());
            vo.setWarn(dto.getWarnCount());
            vo.setErr(dto.getErrCount());
            List<InspectCategoryCountVO> stats = byTask.get(dto.getTaskId());
            if (stats == null) {
                stats = new ArrayList<>();
                byTask.put(dto.getTaskId(), stats);
            }
            stats.add(vo);
        }
        for (InspectTaskVO task : list) {
            List<InspectCategoryCountVO> stats = byTask.get(task.getId());
            task.setCategoryStats(stats == null ? new ArrayList<>() : stats);
        }
    }

    /**
     * DO 转 VO。
     *
     * @param itemDO 明细 DO
     * @return 明细 VO
     */
    private InspectItemVO toItemVO(InspectItem itemDO) {
        InspectItemVO vo = new InspectItemVO();
        vo.setId(itemDO.getId());
        vo.setCategory(itemDO.getCategory());
        vo.setObjectName(itemDO.getObjectName());
        vo.setItemName(itemDO.getItemName());
        vo.setThresholdValue(itemDO.getThresholdValue());
        vo.setActualValue(itemDO.getActualValue());
        vo.setStatus(itemDO.getStatus());
        vo.setNote(itemDO.getNote());
        vo.setServerName(itemDO.getServerName());
        vo.setServerIp(itemDO.getServerIp());
        vo.setVmName(itemDO.getVmName());
        return vo;
    }

    /**
     * 生成结论与处置建议。
     *
     * @param items 明细列表
     * @return 建议列表
     */
    private List<InspectAdviceVO> buildAdvice(List<InspectItemVO> items) {
        List<InspectAdviceVO> list = new ArrayList<>();
        for (InspectItemVO item : items) {
            if (InspectStatus.OK.getCode().equals(item.getStatus())) {
                continue;
            }
            InspectAdviceVO advice = new InspectAdviceVO();
            advice.setLevel(InspectStatus.labelOf(item.getStatus()));
            advice.setObjectName(item.getObjectName());
            String problem = item.getItemName() + "：" + item.getActualValue();
            if (isNote(item.getNote())) {
                problem += "（" + item.getNote() + "）";
            }
            advice.setProblem(problem);
            advice.setAction(isNote(item.getNote())
                    ? item.getNote()
                    : "请检查 " + item.getObjectName() + " 的 " + item.getItemName());
            list.add(advice);
        }
        return list;
    }

    /**
     * 判断说明是否有实际内容。
     *
     * @param note 说明
     * @return true 有内容
     */
    private boolean isNote(String note) {
        return note != null && note.length() > 0 && !"—".equals(note);
    }

    /**
     * 生成单个任务的 CSV。
     *
     * @param task 任务
     * @param rows 明细
     * @return CSV 内容
     */
    private String csvOf(InspectTaskVO task, List<InspectExportItemDTO> rows) {
        StringBuilder sb = new StringBuilder();
        sb.append('﻿');
        sb.append("任务号,巡检时间,基地,子工厂,类别,对象,巡检项,阈值,实测值,结论,说明\n");
        if (rows != null) {
            for (InspectExportItemDTO row : rows) {
                sb.append(csv(task.getTaskNo())).append(',')
                        .append(csv(task.getInspectTime())).append(',')
                        .append(csv(task.getSiteName())).append(',')
                        .append(csv(task.getFactoryName())).append(',')
                        .append(csv(InspectCategory.nameOf(row.getCategory()))).append(',')
                        .append(csv(row.getObjectName())).append(',')
                        .append(csv(row.getItemName())).append(',')
                        .append(csv(row.getThresholdValue())).append(',')
                        .append(csv(row.getActualValue())).append(',')
                        .append(csv(InspectStatus.labelOf(row.getStatus()))).append(',')
                        .append(csv(row.getNote())).append('\n');
            }
        }
        return sb.toString();
    }

    /**
     * CSV 字段转义。
     *
     * @param value 字段值
     * @return 转义后的字段
     */
    private String csv(Object value) {
        if (value == null) {
            return "";
        }
        String text = String.valueOf(value);
        if (text.startsWith("=") || text.startsWith("+") || text.startsWith("-") || text.startsWith("@")) {
            text = "'" + text;
        }
        return "\"" + text.replace("\"", "\"\"") + "\"";
    }
}
