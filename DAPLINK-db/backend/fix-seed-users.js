#!/usr/bin/env node
/**
 * 修复种子用户的密码
 * 为种子数据中的用户设置真实的bcrypt密码哈希
 */

const bcrypt = require('bcrypt');
const { Pool } = require('pg');

async function fixSeedUsers() {
  const pool = new Pool({
    connectionString: process.env.DATABASE_URL || 'postgresql://app:secret@localhost:5433/mydb'
  });
  
  try {
    console.log('🔧 修复种子用户密码...\n');
    
    // 种子用户列表
    const seedUsers = [
      { username: 'alice', email: 'alice@brightdental.com', password: 'alice123' },
      { username: 'bob', email: 'bob@smilecare.com', password: 'bob123' },
      { username: 'carol', email: 'carol@happyteeth.com', password: 'carol123' },
      { username: 'david', email: 'david@familydental.com', password: 'david123' },
      { username: 'eve', email: 'eve@premiumdental.com', password: 'eve123' }
    ];
    
    console.log('📋 种子用户列表:');
    seedUsers.forEach((user, index) => {
      console.log(`  ${index + 1}. ${user.username} (${user.email}) -> 密码: ${user.password}`);
    });
    console.log('');
    
    // 为每个用户设置密码
    for (const user of seedUsers) {
      try {
        // 生成密码哈希
        const saltRounds = 12;
        const passwordHash = await bcrypt.hash(user.password, saltRounds);
        
        // 更新数据库
        const result = await pool.query(
          'UPDATE app_user SET password_hash = $1 WHERE username = $2 RETURNING username, email',
          [passwordHash, user.username]
        );
        
        if (result.rows.length > 0) {
          console.log(`✅ ${user.username}: 密码已更新为 '${user.password}'`);
        } else {
          console.log(`❌ ${user.username}: 用户不存在`);
        }
        
      } catch (error) {
        console.error(`❌ ${user.username}: 更新失败 - ${error.message}`);
      }
    }
    
    console.log('\n🔍 验证更新结果...');
    
    // 验证更新结果
    const result = await pool.query(
      'SELECT username, email, CASE WHEN password_hash LIKE \'$2b$12$PLACEHOLDER_%\' THEN \'placeholder\' ELSE \'real\' END as password_type FROM app_user WHERE username IN (\'alice\', \'bob\', \'carol\', \'david\', \'eve\') ORDER BY username'
    );
    
    console.log('\n📊 更新后的密码状态:');
    console.log('用户名\t\t邮箱\t\t\t\t密码类型');
    console.log('-'.repeat(80));
    result.rows.forEach(row => {
      console.log(`${row.username.padEnd(15)}\t${row.email.padEnd(25)}\t${row.password_type}`);
    });
    
    console.log('\n🎯 现在所有种子用户都可以使用以下凭据登录:');
    seedUsers.forEach(user => {
      console.log(`  ${user.username}: ${user.email} / ${user.password}`);
    });
    
    console.log('\n✅ 种子用户密码修复完成！');
    
  } catch (error) {
    console.error('❌ 修复失败:', error.message);
  } finally {
    await pool.end();
  }
}

// 运行修复
fixSeedUsers();
