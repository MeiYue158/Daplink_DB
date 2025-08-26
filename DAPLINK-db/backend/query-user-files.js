const { Pool } = require('pg');

const pool = new Pool({
  connectionString: process.env.DATABASE_URL || 'postgresql://app:secret@localhost:5433/mydb'
});

async function queryUserFiles() {
  try {
    console.log('🔍 Querying user files from database...\n');
    
    // Query all files
    const allFiles = await pool.query(`
      SELECT 
        uf.id,
        uf.owner_id,
        uf.category,
        uf.original_name,
        uf.mime_type,
        uf.size_bytes,
        uf.storage_key,
        uf.uploaded_at,
        uf.status,
        uf.deleted_at,
        au.username,
        au.email
      FROM user_file uf
      LEFT JOIN app_user au ON uf.owner_id = au.id
      ORDER BY uf.uploaded_at DESC
    `);
    
    console.log(`📊 Total files in database: ${allFiles.rows.length}\n`);
    
    if (allFiles.rows.length > 0) {
      console.log('📋 Recent file uploads:');
      allFiles.rows.forEach((file, index) => {
        console.log(`\n${index + 1}. File: ${file.original_name}`);
        console.log(`   ID: ${file.id}`);
        console.log(`   Owner: ${file.username || 'Unknown'} (${file.email || 'No email'})`);
        console.log(`   Category: ${file.category}`);
        console.log(`   Type: ${file.mime_type}`);
        console.log(`   Size: ${file.size_bytes} bytes`);
        console.log(`   Storage: ${file.storage_key}`);
        console.log(`   Status: ${file.status}`);
        console.log(`   Uploaded: ${file.uploaded_at}`);
        if (file.deleted_at) {
          console.log(`   Deleted: ${file.deleted_at}`);
        }
      });
    }
    
    // Query files for specific user (eve@premiumdental.com)
    const userFiles = await pool.query(`
      SELECT 
        uf.id,
        uf.category,
        uf.original_name,
        uf.mime_type,
        uf.size_bytes,
        uf.storage_key,
        uf.uploaded_at,
        uf.status
      FROM user_file uf
      JOIN app_user au ON uf.owner_id = au.id
      WHERE au.email = 'eve@premiumdental.com'
      ORDER BY uf.uploaded_at DESC
    `);
    
    console.log(`\n👤 Files for eve@premiumdental.com: ${userFiles.rows.length}`);
    if (userFiles.rows.length > 0) {
      userFiles.rows.forEach((file, index) => {
        console.log(`\n   ${index + 1}. ${file.original_name} (${file.category})`);
        console.log(`      Type: ${file.mime_type}, Size: ${file.size_bytes} bytes`);
        console.log(`      Uploaded: ${file.uploaded_at}`);
        console.log(`      Status: ${file.status}`);
      });
    }
    
  } catch (error) {
    console.error('❌ Error:', error.message);
  } finally {
    await pool.end();
  }
}

queryUserFiles();
