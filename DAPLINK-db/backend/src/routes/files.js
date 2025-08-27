// backend/src/routes/files.js
const express = require('express');
const path = require('path');
const fs = require('fs');
const multer = require('multer');
const db = require('../db');
const StorageService = require('../services/StorageService');

const router = express.Router();

// 初始化 StorageService
const storageService = new StorageService();

// 文件类型验证
const allowedFileTypes = {
  csv: ['text/csv', 'application/csv'],
  pdf: ['application/pdf']
};

const allowedCategories = ['p_and_l', 'tax_return', 'procedures', 'productivity'];

// 文件过滤器
const fileFilter = (req, file, cb) => {
  // 由于 multer 的 fileFilter 在 body 解析之前执行，
  // 我们需要在路由处理函数中进行验证
  cb(null, true);
};

// 内存存储配置（用于SHA256计算）
const storage = multer.memoryStorage();

const upload = multer({ 
  storage,
  fileFilter,
  limits: {
    fileSize: 200 * 1024 * 1024, // 200MB limit
    files: 1
  }
}).fields([
  { name: 'file', maxCount: 1 },
  { name: 'owner_id', maxCount: 1 },
  { name: 'category', maxCount: 1 },
  { name: 'file_type', maxCount: 1 }
]);

// 探活路由
router.get('/_alive', (_req, res) => res.json({ ok: true, mount: '/files' }));

// 获取用户文件列表
router.get('/user/:userId', async (req, res) => {
  try {
    const { userId } = req.params;
    
    const result = await db.query(
      `SELECT id, category, original_name, mime_type, size_bytes, 
              storage_key, uploaded_at, status
       FROM user_file 
       WHERE owner_id = $1 AND status = 'active'
       ORDER BY uploaded_at DESC`,
      [userId]
    );
    
    res.json({
      ok: true,
      files: result.rows
    });
    
  } catch (error) {
    console.error('Error fetching user files:', error);
    res.status(500).json({ error: 'internal_error', message: error.message });
  }
});

// 文件上传路由
router.post('/upload', upload, async (req, res) => {
  try {
    // 调试日志
    console.log('[files] Upload request received:');
    console.log('  req.body:', req.body);
    console.log('  req.files:', req.files);
    
    if (!req.files || !req.files.file || req.files.file.length === 0) {
      return res.status(400).json({ error: 'no_file', message: 'No file uploaded' });
    }
    
    const file = req.files.file[0];
    const owner_id = req.body.owner_id;
    const category = req.body.category;
    const file_type = req.body.file_type;
    
    // 调试日志
    console.log('[files] Parsed form data:');
    console.log('  owner_id:', owner_id);
    console.log('  category:', category);
    console.log('  file_type:', file_type);
    console.log('  file:', {
      originalname: file.originalname,
      mimetype: file.mimetype,
      size: file.size
    });
    
    // 验证必需参数
    if (!owner_id || !category || !file_type) {
      return res.status(400).json({ 
        error: 'missing_params', 
        message: 'owner_id, category, and file_type are required',
        received: { owner_id, category, file_type }
      });
    }
    
    // 验证文件类别
    if (!allowedCategories.includes(category)) {
      return res.status(400).json({ 
        error: 'invalid_category', 
        message: `Invalid category. Must be one of: ${allowedCategories.join(', ')}` 
      });
    }
    
    // 验证文件类型
    if (file_type === 'csv') {
      if (!allowedFileTypes.csv.includes(file.mimetype)) {
        return res.status(400).json({ 
          error: 'invalid_file_type', 
          message: 'Invalid CSV file type' 
        });
      }
    } else if (file_type === 'pdf') {
      if (!allowedFileTypes.pdf.includes(file.mimetype)) {
        return res.status(400).json({ 
          error: 'invalid_file_type', 
          message: 'Invalid PDF file type' 
        });
      }
    } else {
      return res.status(400).json({ 
        error: 'invalid_file_type', 
        message: 'Invalid file_type parameter' 
      });
    }
    
    // 验证用户是否存在
    const userCheck = await db.query(
      'SELECT id FROM app_user WHERE id = $1',
      [owner_id]
    );
    
    if (userCheck.rows.length === 0) {
      return res.status(404).json({ 
        error: 'user_not_found', 
        message: 'User not found' 
      });
    }
    
    // 检查用户是否已有同类别文件
    const existingFile = await db.query(
      `SELECT id FROM user_file 
       WHERE owner_id = $1 AND category = $2 AND status = 'active'`,
      [owner_id, category]
    );
    
    if (existingFile.rows.length > 0) {
      // 软删除旧文件
      await db.query(
        `UPDATE user_file SET status = 'replaced', deleted_at = now() 
         WHERE owner_id = $1 AND category = $2 AND status = 'active'`,
        [owner_id, category]
      );
    }
    
    // 计算SHA256哈希值
    const sha256Hex = storageService.calculateSHA256(file.buffer);
    
    // 生成存储路径
    const storageKey = storageService.generateStorageKey(category, file.originalname);
    
    // 使用StorageService保存文件
    //await storageService.saveFile(file.buffer, storageKey);
    await storageService.saveFile(file.buffer, storageKey, file.mimetype);

    
    // 存储文件信息到数据库（包含SHA256）
    const insertResult = await db.query(
      `INSERT INTO user_file (owner_id, category, original_name, mime_type, 
                              size_bytes, storage_key, sha256_hex, status)
       VALUES ($1, $2, $3, $4, $5, $6, $7, 'active')
       RETURNING id, uploaded_at`,
      [
        owner_id,
        category,
        file.originalname,
        file.mimetype,
        file.size,
        storageKey,
        sha256Hex
      ]
    );
    
    if (insertResult.rows.length === 0) {
      throw new Error('Failed to insert file record');
    }
    
    const fileRecord = insertResult.rows[0];
    
    console.log(`[files] File uploaded successfully:`, {
      file_id: fileRecord.id,
      owner_id,
      category,
      original_name: file.originalname,
      size: file.size,
      storage_path: storageKey,
      sha256: sha256Hex
    });
    
    res.status(201).json({
      ok: true,
      file_id: fileRecord.id,
      owner_id,
      category,
      original_name: file.originalname,
      mime_type: file.mimetype,
      size_bytes: file.size,
      storage_key: storageKey,
      sha256_hex: sha256Hex,
      uploaded_at: fileRecord.uploaded_at,
      message: 'File uploaded successfully'
    });
    
  } catch (error) {
    console.error('File upload error:', error);
    
    res.status(500).json({ 
      error: 'internal_error', 
      message: 'File upload failed' 
    });
  }
});

// 错误处理中间件 - 捕获multer验证错误
router.use((error, req, res, next) => {
  if (error instanceof multer.MulterError) {
    if (error.code === 'LIMIT_FILE_SIZE') {
      return res.status(400).json({
        error: 'file_too_large',
        message: 'File size exceeds 200MB limit'
      });
    }
    if (error.code === 'LIMIT_FILE_COUNT') {
      return res.status(400).json({
        error: 'too_many_files',
        message: 'Only one file can be uploaded at a time'
      });
    }
  }
  
  // 处理文件过滤器错误
  if (error.message.includes('Invalid CSV file type') ||
      error.message.includes('Invalid PDF file type') ||
      error.message.includes('Invalid file_type parameter') ||
      error.message.includes('Invalid category')) {
    return res.status(400).json({
      error: 'validation_error',
      message: error.message
    });
  }
  
  console.error('Files router error:', error);
  res.status(500).json({
    error: 'internal_error',
    message: 'File processing failed'
  });
});

// 获取单个文件详情
router.get('/:fileId', async (req, res) => {
  try {
    const { fileId } = req.params;
    
    const result = await db.query(
      `SELECT 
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
       WHERE uf.id = $1`,
      [fileId]
    );
    
    if (result.rows.length === 0) {
      return res.status(404).json({ 
        error: 'file_not_found', 
        message: 'File not found' 
      });
    }
    
    const fileData = result.rows[0];
    res.json({
      ok: true,
      file: {
        id: fileData.id,
        owner_id: fileData.owner_id,
        owner_username: fileData.username,
        owner_email: fileData.email,
        category: fileData.category,
        original_name: fileData.original_name,
        mime_type: fileData.mime_type,
        size_bytes: fileData.size_bytes,
        storage_key: fileData.storage_key,
        uploaded_at: fileData.uploaded_at,
        status: fileData.status,
        deleted_at: fileData.deleted_at
      }
    });
    
  } catch (error) {
    console.error('File retrieval error:', error);
    res.status(500).json({ 
      error: 'internal_error', 
      message: 'File retrieval failed' 
    });
  }
});

// 删除文件（软删除）
router.delete('/:fileId', async (req, res) => {
  try {
    const { fileId } = req.params;
    const { owner_id } = req.body;
    
    if (!owner_id) {
      return res.status(400).json({ 
        error: 'missing_params', 
        message: 'owner_id is required' 
      });
    }
    
    const result = await db.query(
      `UPDATE user_file 
       SET status = 'deleted', deleted_at = now()
       WHERE id = $1 AND owner_id = $2 AND status = 'active'
       RETURNING id`,
      [fileId, owner_id]
    );
    
    if (result.rows.length === 0) {
      return res.status(404).json({ 
        error: 'file_not_found', 
        message: 'File not found or already deleted' 
      });
    }
    
    res.json({
      ok: true,
      message: 'File deleted successfully'
    });
    
  } catch (error) {
    console.error('File deletion error:', error);
    res.status(500).json({ 
      error: 'internal_error', 
      message: 'File deletion failed' 
    });
  }
});

module.exports = router;
