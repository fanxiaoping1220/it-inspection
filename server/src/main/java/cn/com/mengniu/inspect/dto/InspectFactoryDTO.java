package cn.com.mengniu.inspect.dto;

import lombok.Data;

/**
 * 子工厂查询结果 DTO。
 *
 * @author xingchen
 * @date 2026-12-13
 */
@Data
public class InspectFactoryDTO {
    /** 编码 */
    private String code;
    /** 名称 */
    private String name;
}
