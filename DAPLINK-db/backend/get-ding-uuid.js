#!/usr/bin/env node
/**
 * 获取ding用户的UUID
 */

const { Pool } = require('pg');

const pool = new Pool({
  connectionString: process.env.DATABASE_URL || 'postgresql://app:secret@localhost:5433/mydb'
});

async function getDingUUID() {
  try {
    console.log('🔍 获取ding用户的UUID...\n');
    
    const result = await pool.query(
      'SELECT id, username, email, phone, created_at FROM app_user WHERE username = $1',
      ['ding']
    );
    
    if (result.rows.length > 0) {
      const user = result.rows[0];
      console.log('✅ ding用户信息:');
      console.log('  UUID:', user.id);
      console.log('  用户名:', user.username);
      console.log('  邮箱:', user.email);
      console.log('  电话:', user.phone);
      console.log('  创建时间:', user.created_at);
      console.log('\n📋 这个UUID应该用于文件上传的owner_id参数');
    } else {
      console.log('❌ 没有找到ding用户');
    }
    
  } catch (error) {
    console.error('❌ 查询错误:', error.message);
  } finally {
    await pool.end();
  }
}

getDingUUID();
