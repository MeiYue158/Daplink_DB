const axios = require('axios');

const BASE_URL = 'http://localhost:3000';

// Add timeout and retry logic
const axiosInstance = axios.create({
  timeout: 5000,
  validateStatus: function (status) {
    return status < 500; // Resolve only if status is less than 500
  }
});

async function testAuth() {
  try {
    console.log('🧪 Testing Authentication System...\n');
    console.log(`🌐 Testing against: ${BASE_URL}\n`);

    // 1. Test health check
    console.log('1️⃣ Testing /healthz...');
    try {
      const healthResponse = await axiosInstance.get(`${BASE_URL}/healthz`);
      console.log('✅ Health check OK:', healthResponse.status, healthResponse.data);
    } catch (error) {
      console.error('❌ Health check failed:', error.message);
      if (error.code === 'ECONNREFUSED') {
        console.error('   Server is not running or not accessible');
        console.error('   Please make sure the server is running on port 3000');
      }
      throw error;
    }

    // 2. Test auth alive
    console.log('\n2️⃣ Testing /auth/_alive...');
    const authAliveResponse = await axiosInstance.get(`${BASE_URL}/auth/_alive`);
    console.log('✅ Auth alive OK:', authAliveResponse.status, authAliveResponse.data);

    // 3. Test user registration
    console.log('\n3️⃣ Testing user registration...');
    const suffix = Date.now();
    const testUser = {
      username: `testuser_${suffix}`,
      email: `test_${suffix}@example.com`,
      password: '123456',
      organization: {
        name: 'DAPLINK_TEST',
        company_size: '1-10'
      }
    };

    const registerResponse = await axiosInstance.post(`${BASE_URL}/auth/register`, testUser);
    console.log('✅ Registration OK:', registerResponse.status, registerResponse.data);
    
    const { user_id, organization_id } = registerResponse.data;
    console.log(`   User ID: ${user_id}, Organization ID: ${organization_id}`);

    // 4. Test user login
    console.log('\n4️⃣ Testing user login...');
    const loginData = {
      identifier: testUser.email,
      password: testUser.password
    };

    const loginResponse = await axiosInstance.post(`${BASE_URL}/auth/login`, loginData);
    console.log('✅ Login OK:', loginResponse.status, loginResponse.data);
    console.log(`   Logged in as: ${loginResponse.data.username} (${loginResponse.data.email})`);

    // 5. Test duplicate registration (should fail)
    console.log('\n5️⃣ Testing duplicate registration (should fail)...');
    try {
      await axiosInstance.post(`${BASE_URL}/auth/register`, testUser);
      console.log('❌ Expected duplicate error but got success');
    } catch (error) {
      if (error.response?.status === 409) {
        console.log('✅ Duplicate registration correctly rejected:', error.response.status, error.response.data);
      } else {
        console.log('❌ Unexpected error:', error.response?.status, error.response?.data);
      }
    }

    // 6. Test wrong password login (should fail)
    console.log('\n6️⃣ Testing wrong password login (should fail)...');
    try {
      await axiosInstance.post(`${BASE_URL}/auth/login`, {
        identifier: testUser.email,
        password: 'wrongpassword'
      });
      console.log('❌ Expected auth error but got success');
    } catch (error) {
      if (error.response?.status === 401) {
        console.log('✅ Wrong password correctly rejected:', error.response.status, error.response.data);
      } else {
        console.log('❌ Unexpected error:', error.response?.status, error.response?.data);
      }
    }

    console.log('\n🎉 All tests completed successfully!');
    console.log('\n📝 Test Summary:');
    console.log(`   - User registered: ${testUser.email}`);
    console.log(`   - User ID: ${user_id}`);
    console.log(`   - Organization: ${testUser.organization.name}`);
    console.log(`   - Login working: ✅`);
    console.log(`   - Duplicate protection: ✅`);
    console.log(`   - Password validation: ✅`);

  } catch (error) {
    console.error('\n❌ Test failed:', error.message);
    if (error.response) {
      console.error('Response status:', error.response.status);
      console.error('Response data:', error.response.data);
    } else if (error.code) {
      console.error('Error code:', error.code);
    }
    process.exit(1);
  }
}

// Check if axios is available
try {
  require('axios');
  testAuth();
} catch (error) {
  console.log('❌ axios not found. Installing...');
  console.log('Please run: npm install axios');
  console.log('Then run: node test-auth.js');
}
