-- 06 IT巡检建表（两厂 dpp_sys 各执行一次，可重复执行）
-- 回滚：DROP TABLE IF EXISTS it_inspect_item; DROP TABLE IF EXISTS it_inspect_task;

CREATE TABLE IF NOT EXISTS it_inspect_task (
  id            BIGINT       NOT NULL AUTO_INCREMENT COMMENT '主键',
  site_code     VARCHAR(32)  NOT NULL COMMENT '基地编码，如 MAS',
  site_name     VARCHAR(64)  NULL     COMMENT '基地名称，如 马鞍山',
  factory_code  VARCHAR(32)  NOT NULL COMMENT '子工厂编码，如 MAS01',
  factory_name  VARCHAR(64)  NULL     COMMENT '子工厂名称，如 一厂',
  task_no       VARCHAR(64)  NOT NULL COMMENT '任务号 XJ-{site}-{factory}-{yyyyMMdd}-{HHmm}',
  inspect_time  DATETIME     NOT NULL COMMENT '巡检时间',
  total_count   INT          NOT NULL DEFAULT 0 COMMENT '巡检对象总数',
  ok_count      INT          NOT NULL DEFAULT 0 COMMENT '正常数',
  warn_count    INT          NOT NULL DEFAULT 0 COMMENT '预警数',
  err_count     INT          NOT NULL DEFAULT 0 COMMENT '异常数',
  push_status   VARCHAR(16)  NOT NULL DEFAULT 'PENDING' COMMENT 'PENDING/SUCCESS/FAIL',
  push_error    VARCHAR(500) NULL     COMMENT '推送失败原因',
  push_time     DATETIME     NULL     COMMENT '推送完成时间',
  create_time   DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  update_time   DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (id),
  UNIQUE KEY uk_task_no (task_no),
  KEY idx_site_factory_time (site_code, factory_code, inspect_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='巡检任务';

CREATE TABLE IF NOT EXISTS it_inspect_item (
  id              BIGINT       NOT NULL AUTO_INCREMENT COMMENT '主键',
  task_id         BIGINT       NOT NULL COMMENT '任务ID',
  category        VARCHAR(32)  NOT NULL COMMENT 'server/vm/service/device',
  object_name     VARCHAR(128) NULL     COMMENT '对象：服务器/虚机/服务/设备',
  item_name       VARCHAR(128) NULL     COMMENT '巡检项：CPU/磁盘/运行状态/探活/最后有效数据',
  threshold_value VARCHAR(64)  NULL     COMMENT '阈值展示，如 <85%、RUNNING+HTTP200',
  actual_value    VARCHAR(128) NULL     COMMENT '实测值',
  status          VARCHAR(16)  NOT NULL COMMENT 'ok/warn/err',
  note            VARCHAR(500) NULL     COMMENT '说明/建议',
  server_name     VARCHAR(128) NULL     COMMENT '所在服务器名称',
  server_ip       VARCHAR(64)  NULL     COMMENT '所在服务器 IP',
  vm_name         VARCHAR(128) NULL     COMMENT '所在虚拟机',
  sort_no         INT          NOT NULL DEFAULT 0 COMMENT '排序号',
  create_time     DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  update_time     DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (id),
  KEY idx_task (task_id),
  KEY idx_category (category)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='巡检结果明细';
