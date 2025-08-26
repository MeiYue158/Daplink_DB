const db = require('./src/db');

async function testDB() {
  try {
    console.log('Testing database connection...');
    const result = await db.query('SELECT 1 as test');
    console.log('Database connection OK:', result.rows[0]);
    
    console.log('Testing organization table...');
    const orgResult = await db.query('SELECT COUNT(*) as count FROM organization');
    console.log('Organization table OK:', orgResult.rows[0]);
    
    console.log('Testing app_user table...');
    const userResult = await db.query('SELECT COUNT(*) as count FROM app_user');
    console.log('App_user table OK:', userResult.rows[0]);
    
  } catch (error) {
    console.error('Database test failed:', error.message);
    console.error('Error details:', {
      code: error.code,
      constraint: error.constraint,
      detail: error.detail,
      schema: error.schema,
      table: error.table
    });
  } finally {
    process.exit(0);
  }
}

testDB();
