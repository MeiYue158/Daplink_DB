const axios = require('axios');
const FormData = require('form-data');
const fs = require('fs');
const path = require('path');

const BASE_URL = 'http://localhost:3000';

async function testFileUpload() {
  try {
    console.log('🧪 Testing File Upload System...\n');

    // Test 1: Health check
    console.log('1️⃣ Health check...');
    const health = await axios.get(`${BASE_URL}/healthz`);
    console.log('✅ Health check OK:', health.status, health.data);

    // Test 2: Files endpoint alive
    console.log('\n2️⃣ Files endpoint alive...');
    const files = await axios.get(`${BASE_URL}/files/_alive`);
    console.log('✅ Files endpoint OK:', files.status, files.data);

    // Test 3: Test CSV file upload
    console.log('\n3️⃣ Testing CSV file upload...');
    
    // Create a test CSV file
    const testCsvContent = 'month,revenue,expenses\n2024-01,10000,8000\n2024-02,12000,9000';
    const testCsvPath = path.join(__dirname, 'test_pnl.csv');
    fs.writeFileSync(testCsvPath, testCsvContent);
    
    try {
      const formData = new FormData();
      formData.append('file', fs.createReadStream(testCsvPath));
      formData.append('owner_id', 'test-user-123');
      formData.append('category', 'p_and_l');
      formData.append('file_type', 'csv');
      
      const uploadResponse = await axios.post(`${BASE_URL}/files/upload`, formData, {
        headers: {
          ...formData.getHeaders(),
        },
        timeout: 30000
      });
      
      console.log('✅ CSV upload successful:', uploadResponse.status, uploadResponse.data);
      
      // Test 4: Get user files
      console.log('\n4️⃣ Testing get user files...');
      const userFiles = await axios.get(`${BASE_URL}/files/user/test-user-123`);
      console.log('✅ User files retrieved:', userFiles.status, userFiles.data);
      
    } catch (error) {
      console.log('❌ CSV upload failed:', error.response?.status);
      if (error.response?.data) {
        console.log('Response data:', error.response.data);
      }
    } finally {
      // Clean up test file
      if (fs.existsSync(testCsvPath)) {
        fs.unlinkSync(testCsvPath);
      }
    }

    // Test 5: Test PDF file upload
    console.log('\n5️⃣ Testing PDF file upload...');
    
    // Create a test PDF file (simulated)
    const testPdfPath = path.join(__dirname, 'test_tax.pdf');
    const testPdfContent = '%PDF-1.4\n1 0 obj\n<<\n/Type /Catalog\n/Pages 2 0 R\n>>\nendobj\n%%EOF';
    fs.writeFileSync(testPdfPath, testPdfContent);
    
    try {
      const formData = new FormData();
      formData.append('file', fs.createReadStream(testPdfPath));
      formData.append('owner_id', 'test-user-123');
      formData.append('category', 'tax_return');
      formData.append('file_type', 'pdf');
      
      const uploadResponse = await axios.post(`${BASE_URL}/files/upload`, formData, {
        headers: {
          ...formData.getHeaders(),
        },
        timeout: 30000
      });
      
      console.log('✅ PDF upload successful:', uploadResponse.status, uploadResponse.data);
      
    } catch (error) {
      console.log('❌ PDF upload failed:', error.response?.status);
      if (error.response?.data) {
        console.log('Response data:', error.response.data);
      }
    } finally {
      // Clean up test file
      if (fs.existsSync(testPdfPath)) {
        fs.unlinkSync(testPdfPath);
      }
    }

    // Test 6: Test invalid file type
    console.log('\n6️⃣ Testing invalid file type...');
    try {
      const formData = new FormData();
      formData.append('file', fs.createReadStream(__filename)); // Upload this JS file as CSV
      formData.append('owner_id', 'test-user-123');
      formData.append('category', 'p_and_l');
      formData.append('file_type', 'csv');
      
      const uploadResponse = await axios.post(`${BASE_URL}/files/upload`, formData, {
        headers: {
          ...formData.getHeaders(),
        },
        timeout: 30000
      });
      
      console.log('❌ Invalid file type should have failed but succeeded');
      
    } catch (error) {
      if (error.response?.status === 400) {
        console.log('✅ Invalid file type correctly rejected:', error.response.data);
      } else {
        console.log('❌ Unexpected error for invalid file type:', error.response?.status, error.response?.data);
      }
    }

    // Test 7: Test invalid category
    console.log('\n7️⃣ Testing invalid category...');
    try {
      const formData = new FormData();
      formData.append('file', fs.createReadStream(testCsvPath));
      formData.append('owner_id', 'test-user-123');
      formData.append('category', 'invalid_category');
      formData.append('file_type', 'csv');
      
      const uploadResponse = await axios.post(`${BASE_URL}/files/upload`, formData, {
        headers: {
          ...formData.getHeaders(),
        },
        timeout: 30000
      });
      
      console.log('❌ Invalid category should have failed but succeeded');
      
    } catch (error) {
      if (error.response?.status === 400) {
        console.log('✅ Invalid category correctly rejected:', error.response.data);
      } else {
        console.log('❌ Unexpected error for invalid category:', error.response?.status, error.response?.data);
      }
    }

    console.log('\n🎉 All file upload tests completed!');

  } catch (error) {
    console.error('\n❌ Test failed:', error.message);
    if (error.response) {
      console.error('Response status:', error.response.status);
      console.error('Response data:', error.response.data);
    }
  }
}

testFileUpload();
