#!/usr/bin/env node
/**
 * 测试前端上传流程
 * 模拟前端调用后端API的完整过程
 */

const FormData = require('form-data');
const fs = require('fs');
const path = require('path');

async function testFrontendUpload() {
  try {
    console.log('🔍 测试前端上传流程...\n');
    
    // 1. 检查demo7.pdf是否存在
    const pdfPath = path.join(__dirname, 'uploads', 'demo7.pdf');
    if (!fs.existsSync(pdfPath)) {
      console.log('❌ demo7.pdf不存在于uploads目录');
      return;
    }
    
    console.log('✅ 找到demo7.pdf文件');
    console.log('   路径:', pdfPath);
    console.log('   大小:', fs.statSync(pdfPath).size, 'bytes\n');
    
    // 2. 使用ding用户的UUID
    const dingUserId = 'c7b0e59e-d00a-476a-9d9d-7d0c26d4ccfc';
    console.log('🔍 使用ding用户UUID:', dingUserId);
    console.log('   长度:', dingUserId.length);
    console.log('   格式验证:', /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(dingUserId));
    
    // 3. 创建FormData（模拟前端）
    const form = new FormData();
    
    // 添加文件（模拟前端文件上传）
    form.append('file', fs.createReadStream(pdfPath), {
      filename: 'demo7.pdf',
      contentType: 'application/pdf'
    });
    
    // 添加其他字段（模拟前端表单数据）
    form.append('owner_id', dingUserId);
    form.append('category', 'p_and_l');
    form.append('file_type', 'pdf');
    
    console.log('\n📤 准备上传数据:');
    console.log('   owner_id:', dingUserId);
    console.log('   category:', 'p_and_l');
    console.log('   file_type:', 'pdf');
    console.log('   filename:', 'demo7.pdf');
    console.log('   content-type:', 'application/pdf\n');
    
    // 4. 发送请求到后端（模拟前端API调用）
    console.log('🚀 发送上传请求到后端...');
    console.log('   URL: http://localhost:3000/files/upload');
    console.log('   Method: POST');
    console.log('   Content-Type: multipart/form-data\n');
    
    const response = await form.submit('http://localhost:3000/files/upload');
    
    let responseBody = '';
    response.on('data', chunk => {
      responseBody += chunk;
    });
    
    response.on('end', () => {
      console.log('📥 响应状态:', response.statusCode);
      console.log('📥 响应头:', response.headers);
      console.log('📥 响应体:', responseBody);
      
      if (response.statusCode === 201) {
        console.log('\n✅ 上传成功！');
        
        try {
          const data = JSON.parse(responseBody);
          console.log('📊 响应数据:');
          console.log('   文件ID:', data.file_id);
          console.log('   所有者ID:', data.owner_id);
          console.log('   类别:', data.category);
          console.log('   文件名:', data.original_name);
          console.log('   大小:', data.size_bytes, 'bytes');
          console.log('   存储路径:', data.storage_key);
          console.log('   上传时间:', data.uploaded_at);
          
          // 5. 验证文件是否真的存储到数据库
          console.log('\n🔍 验证文件是否存储到数据库...');
          verifyFileInDatabase(data.file_id);
          
        } catch (e) {
          console.log('⚠️ 响应不是有效的JSON格式');
        }
      } else {
        console.log('\n❌ 上传失败！');
        console.log('   状态码:', response.statusCode);
        console.log('   错误信息:', responseBody);
      }
    });
    
    response.on('error', (error) => {
      console.error('❌ 请求错误:', error.message);
    });
    
  } catch (error) {
    console.error('❌ 测试失败:', error.message);
  }
}

async function verifyFileInDatabase(fileId) {
  try {
    const { Pool } = require('pg');
    const pool = new Pool({
      connectionString: process.env.DATABASE_URL || 'postgresql://app:secret@localhost:5433/mydb'
    });
    
    const result = await pool.query(
      'SELECT * FROM user_file WHERE id = $1',
      [fileId]
    );
    
    if (result.rows.length > 0) {
      const file = result.rows[0];
      console.log('✅ 文件在数据库中找到:');
      console.log('   ID:', file.id);
      console.log('   文件名:', file.original_name);
      console.log('   所有者ID:', file.owner_id);
      console.log('   状态:', file.status);
      console.log('   上传时间:', file.uploaded_at);
    } else {
      console.log('❌ 文件在数据库中未找到');
    }
    
    await pool.end();
  } catch (error) {
    console.error('❌ 数据库验证失败:', error.message);
  }
}

// 运行测试
testFrontendUpload();
