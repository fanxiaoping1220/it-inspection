package cn.com.mengniu.inspect;

import org.mybatis.spring.annotation.MapperScan;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

/**
 * IT 系统自动巡检独立服务入口。
 */
@SpringBootApplication
@MapperScan("cn.com.mengniu.inspect.dao")
public class InspectionApplication {

    public static void main(String[] args) {
        SpringApplication.run(InspectionApplication.class, args);
    }
}
