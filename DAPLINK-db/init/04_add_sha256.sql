-- 添加sha256_hex字段到user_file表
-- 这个脚本用于现有数据库的升级

-- 添加sha256_hex字段
ALTER TABLE user_file ADD COLUMN IF NOT EXISTS sha256_hex TEXT;

-- 为现有记录设置默认值（如果有的话）
UPDATE user_file SET sha256_hex = 'pending_calculation' WHERE sha256_hex IS NULL;

-- 添加索引以提高查询性能
CREATE INDEX IF NOT EXISTS ix_user_file_sha256 ON user_file(sha256_hex);

-- 显示更新结果
SELECT 
    'user_file table updated' as status,
    COUNT(*) as total_files,
    COUNT(CASE WHEN sha256_hex IS NOT NULL THEN 1 END) as files_with_sha256
FROM user_file;
