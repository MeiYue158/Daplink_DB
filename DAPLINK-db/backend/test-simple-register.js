const axios = require('axios');

const BASE_URL = 'http://localhost:3000';

async function testSimpleRegister() {
  try {
    console.log('🧪 Simple Registration Test...\n');

    // Test 1: Health check
    console.log('1️⃣ Health check...');
    const health = await axios.get(`${BASE_URL}/healthz`);
    console.log('✅ Health:', health.status, health.data);

    // Test 2: Simple registration (no organization, minimal fields)
    console.log('\n2️⃣ Simple registration (minimal fields)...');
    const suffix = Date.now();
    const simpleUser = {
      email: `simple_${suffix}@example.com`,
      password: '123456'
      // No username, no organization, no other fields
    };

    try {
      const reg = await axios.post(`${BASE_URL}/auth/register`, simpleUser);
      console.log('✅ Simple registration:', reg.status, reg.data);
    } catch (error) {
      console.log('❌ Simple registration failed:', error.response?.status);
      if (error.response?.data) {
        console.log('Response data:', error.response.data);
      }
    }

    // Test 3: Registration with username but no organization
    console.log('\n3️⃣ Registration with username (no organization)...');
    const userWithUsername = {
      username: `user_${suffix}`,
      email: `user_${suffix}@example.com`,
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

    // Test 4: Full registration with organization
    console.log('\n4️⃣ Full registration with organization...');
    const fullUser = {
      username: `full_${suffix}`,
      email: `full_${suffix}@example.com`,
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

  } catch (error) {
    console.error('❌ Test failed:', error.message);
    if (error.response) {
      console.error('Status:', error.response.status);
      console.error('Data:', error.response.data);
    }
  }
}

testSimpleRegister();
