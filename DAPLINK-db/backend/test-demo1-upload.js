#!/usr/bin/env node
/**
 * 测试demo1.pdf上传到后端API
 */

const FormData = require('form-data');
const fs = require('fs');
const path = require('path');

async function testDemo1Upload() {
  try {
    console.log('🔍 测试demo1.pdf上传到后端API...\n');
    
    // 检查demo1.pdf是否存在
    const pdfPath = path.join(__dirname, 'uploads', 'demo1.pdf');
    if (!fs.existsSync(pdfPath)) {
      console.log('❌ demo1.pdf不存在于uploads目录');
      return;
    }
    
    console.log('✅ 找到demo1.pdf文件');
    console.log('   路径:', pdfPath);
    console.log('   大小:', fs.statSync(pdfPath).size, 'bytes\n');
    
    // 创建FormData
    const form = new FormData();
    
    // 添加文件
    form.append('file', fs.createReadStream(pdfPath), {
      filename: 'demo1.pdf',
      contentType: 'application/pdf'
    });
    
    // 添加其他字段
    form.append('owner_id', '88945faf-1cae-4d95-b19c-319a0565560e'); // eve的用户ID
    form.append('category', 'p_and_l');
    form.append('file_type', 'pdf');
    
    console.log('📤 准备上传数据:');
    console.log('   owner_id:', '88945faf-1cae-4d95-b19c-319a0565560e');
    console.log('   category:', 'p_and_l');
    console.log('   file_type:', 'pdf\n');
    
    // 发送请求
    console.log('🚀 发送上传请求...');
    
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
        console.log('\n✅ 上传成功！demo1.pdf已存储到数据库');
        
        // 尝试解析响应
        try {
          const data = JSON.parse(responseBody);
          console.log('📊 响应数据:', JSON.stringify(data, null, 2));
        } catch (e) {
          console.log('⚠️ 响应不是有效的JSON格式');
        }
      } else {
        console.log('\n❌ 上传失败！状态码:', response.statusCode);
      }
    });
    
    response.on('error', (error) => {
      console.error('❌ 请求错误:', error.message);
    });
    
  } catch (error) {
    console.error('❌ 测试失败:', error.message);
  }
}

// 运行测试
testDemo1Upload();
