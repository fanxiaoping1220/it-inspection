package cn.com.mengniu.inspect.enu;

import lombok.AllArgsConstructor;
import lombok.Getter;

/**
 * 巡检结论：ok/warn/err 落库，label 用于页面与导出。
 *
 * @author xingchen
 * @date 2026-12-13
 */
@Getter
@AllArgsConstructor
public enum InspectStatus {

    /** 达标 */
    OK("ok", "达标"),
    /** 预警 */
    WARN("warn", "预警"),
    /** 异常 */
    ERR("err", "异常");

    /** 结论编码 */
    private final String code;
    /** 结论名称 */
    private final String label;

    /**
     * 按编码查枚举。
     *
     * @param code 结论编码
     * @return 枚举；未匹配返回 null
     */
    public static InspectStatus of(Object code) {
        String c = String.valueOf(code);
        for (InspectStatus s : values()) {
            if (s.code.equals(c)) {
                return s;
            }
        }
        return null;
    }

    /**
     * 取结论名称。
     *
     * @param code 结论编码
     * @return 结论名称；未匹配返回“达标”
     */
    public static String labelOf(Object code) {
        InspectStatus s = of(code);
        return s == null ? "达标" : s.label;
    }

    /**
     * 页面筛选值（异常/预警/正常）转 code。
     */
    /**
     * 页面筛选值（异常/预警/正常）转 code。
     *
     * @param label 页面筛选值
     * @return 结论编码；未匹配返回原值
     */
    public static String codeOfLabel(String label) {
        if (label == null) {
            return null;
        }
        if ("正常".equals(label) || "达标".equals(label)) {
            return OK.code;
        }
        for (InspectStatus s : values()) {
            if (s.label.equals(label)) {
                return s.code;
            }
        }
        return label;
    }
}
