const { Pool } = require('pg');

const pool = new Pool({
  connectionString: process.env.DATABASE_URL,
  // 如果未来连的是云上 RDS 且强制 SSL，可改成：
  // ssl: { rejectUnauthorized: false }
});

pool.on('error', (err) => {
  console.error('PG pool error', err);
  process.exit(1);
});

module.exports = {
  query: (text, params) => pool.query(text, params),
  pool,
};

