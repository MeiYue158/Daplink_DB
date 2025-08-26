console.log('[auth.js] router loaded');
const express = require('express');
const bcrypt = require('bcrypt');
const db = require('../db'); // 复用你的 pg Pool 封装
const router = express.Router();

router.get('/_alive', (req, res) => res.json({ ok: true, where: 'auth' }));

router.post('/register', async (req, res) => {
  try {
    const { username, email, phone, birthday, password, role_title, organization } = req.body || {};
    
    // Validate required fields according to database schema
    if (!email || !password) {
      return res.status(400).json({ error: 'missing_fields', message: 'Email and password are required' });
    }
    
    // Generate unique values for required NOT NULL fields if not provided
    const timestamp = Date.now();
    const userData = {
      username: username || `user_${timestamp}`,  // Generate unique username if not provided
      email: email,
      phone: phone || `phone_${timestamp}`,  // Generate unique phone if not provided
      birthday: birthday || '1900-01-01',  // Default birthday
      password: password,
      role_title: role_title || null
    };

    console.log('[register] Starting registration for:', { 
      email: userData.email, 
      username: userData.username, 
      phone: userData.phone,
      birthday: userData.birthday,
      hasOrg: !!organization?.name 
    });

    let organization_id = null;
    if (organization?.name) {
      console.log('[register] Processing organization:', organization.name);
      try {
        const upsert = await db.query(
          `WITH updated AS (
             UPDATE organization
                SET company_size = COALESCE($2, company_size)
              WHERE lower(name) = lower($1)
              RETURNING id
           ),
           inserted AS (
             INSERT INTO organization (name, company_size)
                  SELECT $1, $2
                   WHERE NOT EXISTS (SELECT 1 FROM updated)
               RETURNING id
           )
           SELECT id FROM updated
           UNION ALL
           SELECT id FROM inserted`,
          [organization.name, organization.company_size || null]
        );
        
        if (upsert.rows.length > 0) {
          organization_id = upsert.rows[0].id;
          console.log('[register] Organization upsert result:', { rows: upsert.rows.length, id: organization_id });
        } else {
          console.error('[register] Organization upsert returned no rows');
          // Continue with null organization_id
        }
      } catch (orgError) {
        console.error('[register] Organization upsert failed:', {
          error: orgError.message,
          code: orgError.code,
          constraint: orgError.constraint
        });
        // Continue with null organization_id
      }
    } else {
      console.log('[register] No organization provided, organization_id will be null');
    }

    console.log('[register] Creating user with organization_id:', organization_id);
    
    try {
      console.log('[register] Starting password hashing...');
      const hash = await bcrypt.hash(userData.password, 10);
      console.log('[register] Password hashed successfully');
      
      console.log('[register] Executing user insert query...');
      const ins = await db.query(
        `INSERT INTO app_user(organization_id, username, email, phone, birthday, password_hash, role_title)
         VALUES ($1,$2,$3,$4,$5,$6,$7)
         RETURNING id`,
        [organization_id, userData.username, userData.email, userData.phone, userData.birthday, hash, userData.role_title]
      );
      
      if (ins.rows.length > 0) {
        console.log('[register] User created successfully:', { user_id: ins.rows[0].id });
        res.status(201).json({ 
          user_id: ins.rows[0].id, 
          organization_id,
          message: 'User registered successfully',
          username: userData.username,
          email: userData.email,
          phone: userData.phone,
          birthday: userData.birthday
        });
      } else {
        console.error('[register] User creation returned no rows');
        res.status(500).json({ error: 'user_creation_failed' });
      }
    } catch (userError) {
      console.error('[register] User creation failed:', {
        error: userError.message,
        code: userError.code,
        constraint: userError.constraint,
        detail: userError.detail,
        hint: userError.hint
      });
      
      // Handle specific database errors
      if (userError.code === '23505') {
        // Unique constraint violation
        const field = userError.constraint;
        let errorMessage = 'Duplicate entry';
        if (field && field.includes('email')) errorMessage = 'Email already exists';
        else if (field && field.includes('username')) errorMessage = 'Username already exists';
        else if (field && field.includes('phone')) errorMessage = 'Phone number already exists';
        
        return res.status(409).json({ error: 'duplicate_entry', message: errorMessage, field });
      }
      
      res.status(500).json({ error: 'user_creation_failed', details: userError.message });
    }
  } catch (e) {
    console.error('register error:', {
      code: e?.code,
      constraint: e?.constraint,
      detail: e?.detail,
      message: e?.message,
      table: e?.table,
      column: e?.column,
      stack: e?.stack,
    });

    if (e?.code === '23505') {
      return res.status(409).json({ error: 'duplicate_entry', constraint: e?.constraint });
    }
    return res.status(500).json({ error: 'internal_error' });
  }
});

router.post('/login', async (req, res) => {
  try {
    const { identifier, password } = req.body || {};
    if (!identifier || !password) {
      return res.status(400).json({ error: 'missing_fields', message: 'Email/username and password are required' });
    }

    console.log('[login] Attempting login for:', { identifier: identifier.includes('@') ? 'email' : 'username' });

    const col = identifier.includes('@') ? 'email' : 'username';
    const q = await db.query(
      `SELECT id, username, email, organization_id, password_hash
       FROM app_user WHERE ${col}=$1`,
      [identifier]
    );
    
    if (!q.rows.length) {
      console.log('[login] User not found:', identifier);
      return res.status(401).json({ error: 'invalid_credentials', message: 'Invalid email/username or password' });
    }

    const u = q.rows[0];
    console.log('[login] User found, verifying password...');
    
    const ok = await bcrypt.compare(password, u.password_hash);
    if (!ok) {
      console.log('[login] Password verification failed for user:', identifier);
      return res.status(401).json({ error: 'invalid_credentials', message: 'Invalid email/username or password' });
    }

    console.log('[login] Login successful for user:', u.email);
    res.json({ 
      user_id: u.id, 
      username: u.username, 
      email: u.email, 
      organization_id: u.organization_id,
      message: 'Login successful'
    });
  } catch (e) {
    console.error('[login] Login error:', {
      error: e.message,
      code: e.code,
      stack: e.stack
    });
    res.status(500).json({ error: 'internal_error', message: 'Login failed due to server error' });
  }
});

module.exports = router;   // ← 注意是 exports（不是 export / exprots）
