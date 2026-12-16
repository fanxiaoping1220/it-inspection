package cn.com.mengniu.inspect.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.util.Date;

/**
 * 巡检结果明细（各平台 dpp_sys.it_inspect_item）。
 *
 * @author xingchen
 * @date 2026-12-13
 */
@Data
@TableName("it_inspect_item")
public class InspectItem {

    /** 主键 */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /** 任务 ID */
    private Long taskId;
    /** 巡检分类（server/vm/service/device/system） */
    private String category;
    /** 巡检对象名称 */
    private String objectName;
    /** 巡检项名称 */
    private String itemName;
    /** 阈值展示 */
    private String thresholdValue;
    /** 实测值 */
    private String actualValue;
    /** 巡检结论（ok/warn/err） */
    private String status;
    /** 说明/建议 */
    private String note;
    /** 所在服务器名称 */
    private String serverName;
    /** 所在服务器 IP */
    private String serverIp;
    /** 所在虚拟机 */
    private String vmName;
    /** 排序号 */
    private Integer sortNo;
    /** 创建时间 */
    private Date createTime;
    /** 更新时间 */
    private Date updateTime;
}
