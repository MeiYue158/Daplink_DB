#!/usr/bin/env node
/**
 * 检查demo7.pdf是否在数据库中
 */

const { Pool } = require('pg');

const pool = new Pool({
  connectionString: process.env.DATABASE_URL || 'postgresql://app:secret@localhost:5433/mydb'
});

async function checkDemo7InDB() {
  try {
    console.log('🔍 检查demo7.pdf是否在数据库中...\n');
    
    // 查找demo7.pdf
    const result = await pool.query(
      'SELECT * FROM user_file WHERE original_name = $1 ORDER BY uploaded_at DESC',
      ['demo7.pdf']
    );
    
    if (result.rows.length > 0) {
      console.log('✅ 找到demo7.pdf记录:');
      result.rows.forEach((file, index) => {
        console.log(`\n记录 ${index + 1}:`);
        console.log('  ID:', file.id);
        console.log('  文件名:', file.original_name);
        console.log('  类别:', file.category);
        console.log('  大小:', file.size_bytes, 'bytes');
        console.log('  存储路径:', file.storage_key);
        console.log('  上传时间:', file.uploaded_at);
        console.log('  状态:', file.status);
        console.log('  所有者ID:', file.owner_id);
      });
    } else {
      console.log('❌ 数据库中没有找到demo7.pdf');
    }
    
    // 查找ding用户的文件
    console.log('\n🔍 查找ding用户的文件:');
    const dingResult = await pool.query(
      'SELECT uf.*, au.username, au.email FROM user_file uf JOIN app_user au ON uf.owner_id = au.id WHERE au.username = $1 OR au.email LIKE $2 ORDER BY uf.uploaded_at DESC',
      ['ding', '%ding%']
    );
    
    if (dingResult.rows.length > 0) {
      console.log('✅ 找到ding用户的文件:');
      dingResult.rows.forEach((file, index) => {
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
      console.log('❌ 没有找到ding用户的文件');
    }
    
    // 查找最新的几个文件
    console.log('\n📅 最新的5个文件:');
    const latestResult = await pool.query(
      'SELECT uf.original_name, uf.category, uf.size_bytes, uf.uploaded_at, au.username FROM user_file uf LEFT JOIN app_user au ON uf.owner_id = au.id ORDER BY uf.uploaded_at DESC LIMIT 5'
    );
    
    latestResult.rows.forEach((file, index) => {
      console.log(`${index + 1}. ${file.original_name} (${file.category}) - ${file.size_bytes} bytes - ${file.uploaded_at} - 用户: ${file.username || 'Unknown'}`);
    });
    
  } catch (error) {
    console.error('❌ 查询错误:', error.message);
  } finally {
    await pool.end();
  }
}

checkDemo7InDB();
