const { Pool } = require('pg');

const pool = new Pool({
  connectionString: process.env.DATABASE_URL || 'postgresql://app:secret@localhost:5433/mydb'
});

async function getUserUUID() {
  try {
    console.log('🔍 Getting user UUID from database...');
    
    const result = await pool.query(`
      SELECT id, username, email 
      FROM app_user 
      WHERE email = 'eve@premiumdental.com'
      LIMIT 1
    `);
    
    if (result.rows.length > 0) {
      const user = result.rows[0];
      console.log('✅ Found user:');
      console.log(`  ID: ${user.id}`);
      console.log(`  Username: ${user.username}`);
      console.log(`  Email: ${user.email}`);
      console.log(`\n💡 Use this UUID in your test: '${user.id}'`);
    } else {
      console.log('❌ User not found');
    }
    
  } catch (error) {
    console.error('❌ Error:', error.message);
  } finally {
    await pool.end();
  }
}

getUserUUID();
