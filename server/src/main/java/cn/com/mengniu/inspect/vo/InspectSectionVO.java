package cn.com.mengniu.inspect.vo;

import lombok.Data;

import java.util.List;

/**
 * 一个巡检分类（服务器/虚拟机/服务/单机设备/系统）。
 *
 * @author xingchen
 * @date 2026-12-13
 */
@Data
public class InspectSectionVO {
    /** 分类编码 */
    private String key;
    /** 名称 */
    private String name;
    /** 分类说明 */
    private String desc;
    /** 明细列表 */
    private List<InspectItemVO> items;
}
