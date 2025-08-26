const { Pool } = require('pg');

const pool = new Pool({
  connectionString: process.env.DATABASE_URL || "postgresql://app:secret@localhost:5433/mydb"
});

async function queryDatabase() {
  try {
    console.log('🔍 Querying PostgreSQL Database...\n');
    
    // Test connection
    const client = await pool.connect();
    console.log('✅ Connected to database successfully\n');
    
    // Query 1: Count records in each table
    console.log('1️⃣ Table Record Counts:');
    const countResult = await client.query(`
      SELECT 
        'organization' as table_name, COUNT(*) as count FROM organization
        UNION ALL
        SELECT 'app_user' as table_name, COUNT(*) as count FROM app_user
        UNION ALL
        SELECT 'user_file' as table_name, COUNT(*) as count FROM user_file
    `);
    
    countResult.rows.forEach(row => {
      console.log(`   ${row.table_name}: ${row.count} records`);
    });
    
    // Query 2: Recent users
    console.log('\n2️⃣ Recent Users:');
    const usersResult = await client.query(`
      SELECT 
        username, 
        email, 
        phone,
        created_at,
        organization_id
      FROM app_user 
      ORDER BY created_at DESC 
      LIMIT 10
    `);
    
    if (usersResult.rows.length === 0) {
      console.log('   No users found');
    } else {
      usersResult.rows.forEach((user, index) => {
        console.log(`   ${index + 1}. ${user.username || 'N/A'} (${user.email}) - ${user.phone} - Created: ${user.created_at}`);
      });
    }
    
    // Query 3: Recent organizations
    console.log('\n3️⃣ Recent Organizations:');
    const orgsResult = await client.query(`
      SELECT 
        name, 
        company_size, 
        created_at
      FROM organization 
      ORDER BY created_at DESC 
      LIMIT 10
    `);
    
    if (orgsResult.rows.length === 0) {
      console.log('   No organizations found');
    } else {
      orgsResult.rows.forEach((org, index) => {
        console.log(`   ${index + 1}. ${org.name} (${org.company_size || 'N/A'}) - Created: ${org.created_at}`);
      });
    }
    
    // Query 4: User-Organization relationships
    console.log('\n4️⃣ User-Organization Relationships:');
    const relationshipResult = await client.query(`
      SELECT 
        u.username,
        u.email,
        o.name as org_name,
        o.company_size,
        u.created_at as user_created
      FROM app_user u
      LEFT JOIN organization o ON u.organization_id = o.id
      ORDER BY u.created_at DESC
      LIMIT 10
    `);
    
    if (relationshipResult.rows.length === 0) {
      console.log('   No relationships found');
    } else {
      relationshipResult.rows.forEach((rel, index) => {
        const orgInfo = rel.org_name ? `${rel.org_name} (${rel.org_company_size || 'N/A'})` : 'No organization';
        console.log(`   ${index + 1}. ${rel.username || 'N/A'} (${rel.email}) → ${orgInfo}`);
      });
    }
    
    // Query 5: Database schema info
    console.log('\n5️⃣ Database Schema Info:');
    const schemaResult = await client.query(`
      SELECT 
        table_name,
        column_name,
        data_type,
        is_nullable,
        column_default
      FROM information_schema.columns 
      WHERE table_schema = 'public' 
        AND table_name IN ('organization', 'app_user', 'user_file')
      ORDER BY table_name, ordinal_position
    `);
    
    let currentTable = '';
    schemaResult.rows.forEach(row => {
      if (row.table_name !== currentTable) {
        currentTable = row.table_name;
        console.log(`   Table: ${currentTable}`);
      }
      const nullable = row.is_nullable === 'YES' ? 'NULL' : 'NOT NULL';
      const defaultVal = row.column_default ? ` DEFAULT ${row.column_default}` : '';
      console.log(`     ${row.column_name}: ${row.data_type} ${nullable}${defaultVal}`);
    });
    
    client.release();
    console.log('\n🎉 Database query completed successfully!');
    
  } catch (error) {
    console.error('❌ Database query failed:', error.message);
    if (error.code) {
      console.error('Error code:', error.code);
    }
  } finally {
    await pool.end();
  }
}

// Run the query
queryDatabase();
