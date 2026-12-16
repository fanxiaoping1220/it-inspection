package cn.com.mengniu.inspect.enu;

import lombok.AllArgsConstructor;
import lombok.Getter;

/**
 * 巡检分类：code 落库，name/desc/order 用于页面展示与排序。
 *
 * @author xingchen
 * @date 2026-12-13
 */
@Getter
@AllArgsConstructor
public enum InspectCategory {

    /** 服务器性能 */
    SERVER("server", "服务器性能", "应用/存储服务器 CPU、内存、磁盘", 0),
    /** 虚拟机运行状态 */
    VM("vm", "虚拟机运行状态", "宿主机上各虚拟机运行状态", 1),
    /** 服务运行状态 */
    SERVICE("service", "服务运行状态", "supervisor 进程 + 端口/HTTP 探活", 2),
    /** 单机设备采集 */
    DEVICE("device", "单机设备采集", "按“最后有效数据时间”判定停更/掉线", 3),
    /** 系统 */
    SYSTEM("system", "系统", "巡检任务自身执行情况", 4);

    /** 分类编码 */
    private final String code;
    /** 分类名称 */
    private final String name;
    /** 分类说明 */
    private final String desc;
    /** 排序号 */
    private final int order;

    /**
     * 按编码查枚举。
     *
     * @param code 分类编码
     * @return 枚举；未匹配返回 null
     */
    public static InspectCategory of(String code) {
        for (InspectCategory c : values()) {
            if (c.code.equals(code)) {
                return c;
            }
        }
        return null;
    }

    /**
     * 取分类名称。
     *
     * @param code 分类编码
     * @return 分类名称；未匹配返回原编码
     */
    public static String nameOf(String code) {
        InspectCategory c = of(code);
        return c == null ? code : c.name;
    }

    /**
     * 取排序号。
     *
     * @param code 分类编码
     * @return 排序号；未匹配返回 99
     */
    public static int orderOf(String code) {
        InspectCategory c = of(code);
        return c == null ? 99 : c.order;
    }
}
