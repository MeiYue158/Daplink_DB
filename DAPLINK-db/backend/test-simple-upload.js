#!/usr/bin/env node
/**
 * 简单测试文件上传
 */

const FormData = require('form-data');
const fs = require('fs');
const path = require('path');

async function testUpload() {
  try {
    console.log('🔍 简单测试文件上传...\n');
    
    // 检查文件
    const pdfPath = path.join(__dirname, 'uploads', 'demo7.pdf');
    if (!fs.existsSync(pdfPath)) {
      console.log('❌ demo7.pdf不存在');
      return;
    }
    
    console.log('✅ 文件存在:', pdfPath);
    console.log('   大小:', fs.statSync(pdfPath).size, 'bytes\n');
    
    // 创建FormData
    const form = new FormData();
    form.append('file', fs.createReadStream(pdfPath), 'demo7.pdf');
    form.append('owner_id', 'c7b0e59e-d00a-476a-9d9d-7d0c26d4ccfc');
    form.append('category', 'p_and_l');
    form.append('file_type', 'pdf');
    
    console.log('📤 准备上传...');
    console.log('   owner_id: c7b0e59e-d00a-476a-9d9d-7d0c26d4ccfc');
    console.log('   category: p_and_l');
    console.log('   file_type: pdf\n');
    
    // 使用fetch替代form.submit
    const { default: fetch } = await import('node-fetch');
    
    const response = await fetch('http://localhost:3000/files/upload', {
      method: 'POST',
      body: form
    });
    
    console.log('📥 响应状态:', response.status);
    console.log('📥 响应头:', Object.fromEntries(response.headers.entries()));
    
    const responseText = await response.text();
    console.log('📥 响应体:', responseText);
    
    if (response.status === 201) {
      console.log('\n✅ 上传成功！');
      try {
        const data = JSON.parse(responseText);
        console.log('📊 文件ID:', data.file_id);
        console.log('📊 所有者ID:', data.owner_id);
      } catch (e) {
        console.log('⚠️ 响应不是JSON格式');
      }
    } else {
      console.log('\n❌ 上传失败！');
    }
    
  } catch (error) {
    console.error('❌ 错误:', error.message);
  }
}

testUpload();
