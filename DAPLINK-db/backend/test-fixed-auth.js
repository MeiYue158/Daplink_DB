const axios = require('axios');

const BASE_URL = 'http://localhost:3000';

async function testFixedAuth() {
  try {
    console.log('🧪 Testing Fixed Authentication System...\n');

    // Test 1: Health check
    console.log('1️⃣ Health check...');
    const health = await axios.get(`${BASE_URL}/healthz`);
    console.log('✅ Health check OK:', health.status, health.data);

    // Test 2: Auth alive
    console.log('\n2️⃣ Auth alive...');
    const auth = await axios.get(`${BASE_URL}/auth/_alive`);
    console.log('✅ Auth alive OK:', auth.status, auth.data);

    // Test 3: Simple registration (minimal fields)
    console.log('\n3️⃣ Simple registration (minimal fields)...');
    const suffix1 = Date.now();
    const simpleUser = {
      email: `simple_${suffix1}@example.com`,
      password: '123456'
      // No username, no organization, no other fields - will be auto-generated
    };

    try {
      const reg = await axios.post(`${BASE_URL}/auth/register`, simpleUser);
      console.log('✅ Simple registration:', reg.status, reg.data);
      
      // Test 4: Login with simple user
      console.log('\n4️⃣ Login with simple user...');
      const loginData = {
        identifier: simpleUser.email,
        password: simpleUser.password
      };
      
      const login = await axios.post(`${BASE_URL}/auth/login`, loginData);
      console.log('✅ Login successful:', login.status, login.data);
      
    } catch (error) {
      console.log('❌ Simple registration failed:', error.response?.status);
      if (error.response?.data) {
        console.log('Response data:', error.response.data);
      }
    }

    // Test 5: Registration with username (no organization)
    console.log('\n5️⃣ Registration with username (no organization)...');
    const suffix2 = Date.now() + 1;
    const userWithUsername = {
      username: `user_${suffix2}`,
      email: `user_${suffix2}@example.com`,
      password: '123456'
      // No organization
    };

    try {
      const reg = await axios.post(`${BASE_URL}/auth/register`, userWithUsername);
      console.log('✅ Username registration:', reg.status, reg.data);
    } catch (error) {
      console.log('❌ Username registration failed:', error.response?.status);
      if (error.response?.data) {
        console.log('Response data:', error.response.data);
      }
    }

    // Test 6: Full registration with organization
    console.log('\n6️⃣ Full registration with organization...');
    const suffix3 = Date.now() + 2;
    const fullUser = {
      username: `full_${suffix3}`,
      email: `full_${suffix3}@example.com`,
      password: '123456',
      organization: {
        name: 'TEST_ORG',
        company_size: '1-10'
      }
    };

    try {
      const reg = await axios.post(`${BASE_URL}/auth/register`, fullUser);
      console.log('✅ Full registration:', reg.status, reg.data);
    } catch (error) {
      console.log('❌ Full registration failed:', error.response?.status);
      if (error.response?.data) {
        console.log('Response data:', error.response.data);
      }
    }

    // Test 7: Duplicate registration (should fail)
    console.log('\n7️⃣ Duplicate registration (should fail)...');
    try {
      await axios.post(`${BASE_URL}/auth/register`, simpleUser);
      console.log('❌ Expected duplicate error but got success');
    } catch (error) {
      if (error.response?.status === 409) {
        console.log('✅ Duplicate registration correctly rejected:', error.response.status, error.response.data);
      } else {
        console.log('❌ Unexpected error:', error.response?.status, error.response.data);
      }
    }

    console.log('\n🎉 All tests completed!');

  } catch (error) {
    console.error('\n❌ Test failed:', error.message);
    if (error.response) {
      console.error('Response status:', error.response.status);
      console.error('Response data:', error.response.data);
    }
  }
}

testFixedAuth();
