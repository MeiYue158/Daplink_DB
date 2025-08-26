#!/usr/bin/env node
/**
 * 检查ding用户的文件
 */

const { Pool } = require('pg');

const pool = new Pool({
  connectionString: process.env.DATABASE_URL || 'postgresql://app:secret@localhost:5433/mydb'
});

async function checkDingFiles() {
  try {
    console.log('🔍 专门检查ding用户的文件...\n');
    
    // 查找ding用户的文件
    const result = await pool.query(
      'SELECT uf.*, au.username, au.email FROM user_file uf JOIN app_user au ON uf.owner_id = au.id WHERE au.username = $1 ORDER BY uf.uploaded_at DESC',
      ['ding']
    );
    
    if (result.rows.length > 0) {
      console.log('✅ 找到ding用户的文件:');
      result.rows.forEach((file, index) => {
        console.log(`\n文件 ${index + 1}:`);
        console.log('  文件名:', file.original_name);
        console.log('  类别:', file.category);
        console.log('  大小:', file.size_bytes, 'bytes');
        console.log('  上传时间:', file.uploaded_at);
        console.log('  状态:', file.status);
        console.log('  用户名:', file.username);
        console.log('  邮箱:', file.email);
      });
    } else {
      console.log('❌ ding用户没有上传任何文件');
    }
    
    // 查找ding用户信息
    console.log('\n🔍 查找ding用户信息:');
    const userResult = await pool.query(
      'SELECT id, username, email, phone, birthday, created_at FROM app_user WHERE username = $1',
      ['ding']
    );
    
    if (userResult.rows.length > 0) {
      const user = userResult.rows[0];
      console.log('✅ 找到ding用户:');
      console.log('  ID:', user.id);
      console.log('  用户名:', user.username);
      console.log('  邮箱:', user.email);
      console.log('  电话:', user.phone);
      console.log('  生日:', user.birthday);
      console.log('  创建时间:', user.created_at);
    } else {
      console.log('❌ 没有找到ding用户');
    }
    
  } catch (error) {
    console.error('❌ 查询错误:', error.message);
  } finally {
    await pool.end();
  }
}

checkDingFiles();
