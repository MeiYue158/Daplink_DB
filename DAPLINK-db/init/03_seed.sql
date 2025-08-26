-- 示例诊所
INSERT INTO organization (name, company_size) VALUES ('Bright Dental', '11-50');
INSERT INTO organization (name, company_size) VALUES ('SmileCare Clinic', '51-200');
INSERT INTO organization (name, company_size) VALUES ('Happy Teeth Center', '1-10');
INSERT INTO organization (name, company_size) VALUES ('Family Dental Group', '201-500');
INSERT INTO organization (name, company_size) VALUES ('Premium Dental Solutions', '11-50');

-- 示例用户（注意：password_hash 是假的，需要你用 bcrypt/argon2 生成）
-- Bright Dental
INSERT INTO app_user (organization_id, username, email, phone, birthday, password_hash, role_title)
VALUES (
  (SELECT id FROM organization WHERE name='Bright Dental'),
  'alice',
  'alice@brightdental.com',
  '+1-212-555-0101',
  '1995-05-06',
  '$2b$12$PLACEHOLDER_HASH',
  'Clinic Admin'
);

-- SmileCare Clinic
INSERT INTO app_user (organization_id, username, email, phone, birthday, password_hash, role_title)
VALUES (
  (SELECT id FROM organization WHERE name='SmileCare Clinic'),
  'bob',
  'bob@smilecare.com',
  '+1-312-555-0202',
  '1988-09-14',
  '$2b$12$PLACEHOLDER_HASH',
  'Dentist'
);

-- Happy Teeth Center
INSERT INTO app_user (organization_id, username, email, phone, birthday, password_hash, role_title)
VALUES (
  (SELECT id FROM organization WHERE name='Happy Teeth Center'),
  'carol',
  'carol@happyteeth.com',
  '+1-646-555-0303',
  '1992-03-22',
  '$2b$12$PLACEHOLDER_HASH',
  'Assistant'
);

-- Family Dental Group
INSERT INTO app_user (organization_id, username, email, phone, birthday, password_hash, role_title)
VALUES (
  (SELECT id FROM organization WHERE name='Family Dental Group'),
  'david',
  'david@familydental.com',
  '+1-415-555-0404',
  '1985-07-11',
  '$2b$12$PLACEHOLDER_HASH',
  'Manager'
);

-- Premium Dental Solutions
INSERT INTO app_user (organization_id, username, email, phone, birthday, password_hash, role_title)
VALUES (
  (SELECT id FROM organization WHERE name='Premium Dental Solutions'),
  'eve',
  'eve@premiumdental.com',
  '+1-718-555-0505',
  '1990-11-29',
  '$2b$12$PLACEHOLDER_HASH',
  'Clinic Admin'
);

-- 示例文件（每个用户一个）
INSERT INTO user_file (owner_id, category, original_name, mime_type, size_bytes, storage_key)
VALUES ((SELECT id FROM app_user WHERE username='alice'), 'p_and_l', 'P&L_2024_Q4.pdf', 'application/pdf', 523456, 'uploads/alice/P&L_2024_Q4.pdf');

INSERT INTO user_file (owner_id, category, original_name, mime_type, size_bytes, storage_key)
VALUES ((SELECT id FROM app_user WHERE username='bob'), 'tax_return', 'TaxReturn_2023.pdf', 'application/pdf', 634128, 'uploads/bob/TaxReturn_2023.pdf');

INSERT INTO user_file (owner_id, category, original_name, mime_type, size_bytes, storage_key)
VALUES ((SELECT id FROM app_user WHERE username='carol'), 'procedures', 'Procedures_2025.xlsx', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', 15422, 'uploads/carol/Procedures_2025.xlsx');

INSERT INTO user_file (owner_id, category, original_name, mime_type, size_bytes, storage_key)
VALUES ((SELECT id FROM app_user WHERE username='david'), 'productivity', 'Productivity_Report.csv', 'text/csv', 9823, 'uploads/david/Productivity_Report.csv');

INSERT INTO user_file (owner_id, category, original_name, mime_type, size_bytes, storage_key)
VALUES ((SELECT id FROM app_user WHERE username='eve'), 'p_and_l', 'P&L_2023_Q3.pdf', 'application/pdf', 412778, 'uploads/eve/P&L_2023_Q3.pdf');
