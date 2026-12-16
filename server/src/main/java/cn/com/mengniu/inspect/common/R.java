package cn.com.mengniu.inspect.common;

import java.util.HashMap;

/**
 * 统一响应包装，保持与原巡检接口一致的 code/msg/data 结构。
 */
public class R extends HashMap<String, Object> {

    /** 成功码，与原平台保持一致 */
    public static final int SUCCESS_CODE = 10200;
    /** 业务失败码 */
    public static final int FAIL_CODE = 10201;
    /** 系统错误码 */
    public static final int ERROR_CODE = 10500;

    public R() {
    }

    public R(int code, String msg) {
        put("code", code);
        put("msg", msg);
    }

    @Override
    public R put(String key, Object value) {
        super.put(key, value);
        return this;
    }

    public static R ok() {
        return new R(SUCCESS_CODE, "成功");
    }

    public static R ok(String msg) {
        return new R(SUCCESS_CODE, msg);
    }

    public static R fail(String msg) {
        return new R(FAIL_CODE, msg);
    }

    public static R error() {
        return new R(ERROR_CODE, "错误");
    }

    public static R error(String msg) {
        return new R(ERROR_CODE, msg);
    }
}
