-- IT 系统巡检外链菜单（在 platform 的 dpp_sys 执行）
-- 说明：本项目的巡检页面是独立服务，platform 只新增一个跳转菜单，不新增巡检表。
-- 执行前按现场修改：@inspect_url、@sys_code、@module_codes。
-- @sys_code 必须指向 sys_module 中 module_type != '1' 的外链模块（外链菜单才会按外部链接渲染）；
-- UAA 新平台 @module_codes 通常为 'dpp'；CAS 旧平台按现场 sys_menu 存量口径（空串或模块编码）确认。

SET NAMES utf8mb4 COLLATE utf8mb4_general_ci;

SET @inspect_url = 'http://10.253.128.130:18090/';
SET @sys_code = 'monitorjiankong';
SET @module_codes = 'dpp';
SET @role_code = 'superadmin';

INSERT INTO sys_menu
(id, menu_code, parent_code, parent_codes, tree_sort, tree_leaf, tree_level,
 menu_name, menu_type, menu_href, menu_target, menu_icon, menu_color, permission,
 is_show, sys_code, module_codes, create_user, create_time, update_user, update_time, remarks, del_flag)
SELECT REPLACE(UUID(), '-', ''), 'itInspectLink', '', '', 99, '1', 1,
       'IT系统巡检', '2', @inspect_url, 'blank', 'icon iconfont icon-preview', NULL, 'inspect:report:list',
       '1', @sys_code, @module_codes, 'system', NOW(), 'system', NOW(), 'IT系统自动巡检外链', 0
FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM sys_menu WHERE menu_code = 'itInspectLink' AND del_flag = 0);

UPDATE sys_menu
SET menu_href = @inspect_url,
    menu_target = 'blank',
    sys_code = @sys_code,
    module_codes = @module_codes,
    del_flag = 0
WHERE menu_code = 'itInspectLink';

SET @menu_id = (SELECT id FROM sys_menu WHERE menu_code = 'itInspectLink' AND del_flag = 0 LIMIT 1);
SET @role_id = (SELECT id FROM sys_role WHERE role_code = @role_code AND del_flag = 0 LIMIT 1);

INSERT INTO sys_role_menu (id, role_code, menu_code)
SELECT REPLACE(UUID(), '-', ''), CAST(@role_id AS CHAR), CAST(@menu_id AS CHAR)
FROM DUAL
WHERE @role_id IS NOT NULL AND @menu_id IS NOT NULL
  AND NOT EXISTS (SELECT 1 FROM sys_role_menu
                  WHERE role_code = CAST(@role_id AS CHAR) AND menu_code = CAST(@menu_id AS CHAR));
