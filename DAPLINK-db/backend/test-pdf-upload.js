const axios = require('axios');
const FormData = require('form-data');
const fs = require('fs');
const path = require('path');

const BASE_URL = 'http://localhost:3000';

async function testPDFUpload() {
  try {
    console.log('🧪 Testing PDF File Upload...\n');

    // Test 1: Health check
    console.log('1️⃣ Health check...');
    try {
      const health = await axios.get(`${BASE_URL}/healthz`);
      console.log('✅ Health check OK:', health.status);
    } catch (error) {
      console.log('❌ Health check failed:', error.message);
      return;
    }

    // Test 2: Files endpoint alive
    console.log('\n2️⃣ Files endpoint alive...');
    try {
      const files = await axios.get(`${BASE_URL}/files/_alive`);
      console.log('✅ Files endpoint OK:', files.status);
    } catch (error) {
      console.log('❌ Files endpoint failed:', error.message);
      return;
    }

    // Test 3: Test PDF upload with valid data
    console.log('\n3️⃣ Testing PDF upload...');
    
    // Create a test PDF file (simulate PDF content)
    const testPdfContent = '%PDF-1.4\n1 0 obj\n<<\n/Type /Catalog\n/Pages 2 0 R\n>>\nendobj\n2 0 obj\n<<\n/Type /Pages\n/Kids [3 0 R]\n/Count 1\n>>\nendobj\n3 0 obj\n<<\n/Type /Page\n/Parent 2 0 R\n/MediaBox [0 0 612 792]\n/Contents 4 0 R\n>>\nendobj\n4 0 obj\n<<\n/Length 44\n>>\nstream\nBT\n/F1 12 Tf\n72 720 Td\n(Test PDF Content) Tj\nET\nendstream\nendobj\nxref\n0 5\n0000000000 65535 f \n0000000009 00000 n \n0000000058 00000 n \n0000000115 00000 n \n0000000204 00000 n \ntrailer\n<<\n/Size 5\n/Root 1 0 R\n>>\nstartxref\n297\n%%EOF';
    const testPdfPath = path.join(__dirname, 'test_tax_return.pdf');
    
    try {
      // Ensure we can write to the directory
      fs.writeFileSync(testPdfPath, testPdfContent);
      console.log('✅ Test PDF file created successfully');
      
      const formData = new FormData();
      formData.append('file', fs.createReadStream(testPdfPath), 'test_tax_return.pdf'); // Add filename
      formData.append('owner_id', '88945faf-1cae-4d95-b19c-319a0565560e'); // Use existing user UUID
      formData.append('category', 'tax_return');
      formData.append('file_type', 'pdf');
      
      console.log('📤 Uploading PDF file...');
      const uploadResponse = await axios.post(`${BASE_URL}/files/upload`, formData, {
        headers: {
          ...formData.getHeaders(),
        },
        timeout: 30000
      });
      
      console.log('✅ PDF upload successful:', uploadResponse.status);
      console.log('Response:', JSON.stringify(uploadResponse.data, null, 2));
      
    } catch (error) {
      console.log('❌ PDF upload failed:', error.response?.status || error.message);
      if (error.response?.data) {
        console.log('Error details:', JSON.stringify(error.response.data, null, 2));
      }
    } finally {
      // Clean up test file
      try {
        if (fs.existsSync(testPdfPath)) {
          fs.unlinkSync(testPdfPath);
          console.log('✅ Test PDF file cleaned up');
        }
      } catch (cleanupError) {
        console.log('⚠️ Failed to cleanup test file:', cleanupError.message);
      }
    }

    // Test 4: Test invalid PDF file type (should fail)
    console.log('\n4️⃣ Testing invalid PDF file type (should fail)...');
    try {
      const formData = new FormData();
      formData.append('file', fs.createReadStream(__filename), 'test.js'); // Upload JS file as PDF
      formData.append('owner_id', '88945faf-1cae-4d95-b19c-319a0565560e'); // Use existing user UUID
      formData.append('category', 'tax_return');
      formData.append('file_type', 'pdf');
      
      console.log('📤 Attempting to upload JS file as PDF...');
      const uploadResponse = await axios.post(`${BASE_URL}/files/upload`, formData, {
        headers: {
          ...formData.getHeaders(),
        },
        timeout: 30000
      });
      
      console.log('❌ Invalid file type should have failed but succeeded');
      console.log('Response:', JSON.stringify(uploadResponse.data, null, 2));
      
    } catch (error) {
      if (error.response?.status === 400) {
        console.log('✅ Invalid file type correctly rejected:', error.response.status);
        console.log('Error message:', error.response.data?.message || 'No message');
      } else {
        console.log('❌ Unexpected error for invalid file type:', error.response?.status || error.message);
        if (error.response?.data) {
          console.log('Error details:', JSON.stringify(error.response.data, null, 2));
        }
      }
    }

    // Test 5: Test different PDF categories
    console.log('\n5️⃣ Testing different PDF categories...');
    
    const categories = ['procedures', 'productivity'];
    for (const category of categories) {
      try {
        console.log(`\n📤 Testing category: ${category}`);
        
        // Create a simple test PDF for each category
        const testPdfContent = `%PDF-1.4\n1 0 obj\n<<\n/Type /Catalog\n/Pages 2 0 R\n>>\nendobj\n2 0 obj\n<<\n/Type /Pages\n/Kids [3 0 R]\n/Count 1\n>>\nendobj\n3 0 obj\n<<\n/Type /Page\n/Parent 2 0 R\n/MediaBox [0 0 612 792]\n/Contents 4 0 R\n>>\nendobj\n4 0 obj\n<<\n/Length 44\n>>\nstream\nBT\n/F1 12 Tf\n72 720 Td\n(${category} Test) Tj\nET\nendstream\nendobj\nxref\n0 5\n0000000000 65535 f \n0000000009 00000 n \n0000000058 00000 n \n0000000115 00000 n \n0000000204 00000 n \ntrailer\n<<\n/Size 5\n/Root 1 0 R\n>>\nstartxref\n297\n%%EOF`;
        const testPdfPath = path.join(__dirname, `test_${category}.pdf`);
        
        fs.writeFileSync(testPdfPath, testPdfContent);
        
        const formData = new FormData();
        formData.append('file', fs.createReadStream(testPdfPath), `test_${category}.pdf`);
        formData.append('owner_id', '88945faf-1cae-4d95-b19c-319a0565560e');
        formData.append('category', category);
        formData.append('file_type', 'pdf');
        
        const uploadResponse = await axios.post(`${BASE_URL}/files/upload`, formData, {
          headers: {
            ...formData.getHeaders(),
          },
          timeout: 30000
        });
        
        console.log(`✅ ${category} PDF upload successful:`, uploadResponse.status);
        
        // Clean up
        fs.unlinkSync(testPdfPath);
        
      } catch (error) {
        console.log(`❌ ${category} PDF upload failed:`, error.response?.status || error.message);
        if (error.response?.data) {
          console.log('Error details:', JSON.stringify(error.response.data, null, 2));
        }
      }
    }

    console.log('\n🎉 PDF upload tests completed!');

  } catch (error) {
    console.error('\n❌ Test failed:', error.message);
    if (error.response) {
      console.error('Response status:', error.response.status);
      console.error('Response data:', error.response.data);
    }
  }
}

// Check if required modules are available
try {
  require('axios');
  require('form-data');
  console.log('✅ All required modules are available');
  testPDFUpload();
} catch (moduleError) {
  console.error('❌ Missing required module:', moduleError.message);
  console.log('\n💡 Please install missing dependencies:');
  console.log('npm install axios form-data');
}
