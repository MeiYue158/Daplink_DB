-- 组织/诊所
CREATE TABLE organization (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name TEXT NOT NULL,
  company_size TEXT,
  created_at TIMESTAMPTZ DEFAULT now()
);
CREATE UNIQUE INDEX ux_org_name_lower ON organization (lower(name));

-- 用户
CREATE TABLE app_user (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  organization_id UUID REFERENCES organization(id) ON DELETE SET NULL,
  username CITEXT NOT NULL UNIQUE,
  email CITEXT NOT NULL UNIQUE,
  phone TEXT NOT NULL UNIQUE,
  birthday DATE NOT NULL,
  password_hash TEXT NOT NULL,
  role_title TEXT,
  created_at TIMESTAMPTZ DEFAULT now(),
  updated_at TIMESTAMPTZ DEFAULT now()
);

-- 文件类别
DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'file_category') THEN
    CREATE TYPE file_category AS ENUM ('p_and_l','tax_return','procedures','productivity');
  END IF;
END$$;

-- 用户上传的文件
CREATE TABLE user_file (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  owner_id UUID NOT NULL REFERENCES app_user(id) ON DELETE CASCADE,
  category file_category NOT NULL,
  original_name TEXT NOT NULL,
  mime_type TEXT NOT NULL,
  size_bytes BIGINT NOT NULL,
  storage_key TEXT NOT NULL,
  sha256_hex TEXT,
  uploaded_at TIMESTAMPTZ DEFAULT now(),
  status TEXT NOT NULL DEFAULT 'active',
  deleted_at TIMESTAMPTZ
);

-- 常用索引
CREATE INDEX ix_user_file_owner      ON user_file(owner_id);
CREATE INDEX ix_user_file_category   ON user_file(category);
CREATE INDEX ix_user_file_status     ON user_file(status);
CREATE INDEX ix_user_file_uploaded   ON user_file(uploaded_at DESC);
