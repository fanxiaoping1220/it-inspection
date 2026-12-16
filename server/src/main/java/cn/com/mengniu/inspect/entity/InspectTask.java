package cn.com.mengniu.inspect.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.util.Date;

/**
 * 巡检任务（各平台 dpp_sys.it_inspect_task）。
 *
 * @author xingchen
 * @date 2026-12-13
 */
@Data
@TableName("it_inspect_task")
public class InspectTask {

    /** 主键 */
    @TableId(value = "id", type = IdType.AUTO)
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
    private Date inspectTime;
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
    private Date pushTime;
    /** 创建时间 */
    private Date createTime;
    /** 更新时间 */
    private Date updateTime;
}
