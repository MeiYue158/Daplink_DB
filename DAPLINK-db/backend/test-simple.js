const axios = require('axios');

const BASE_URL = 'http://localhost:3000';

async function testSimple() {
  try {
    console.log('🧪 Simple Registration Test...\n');

    // Test 1: Health check
    console.log('1️⃣ Health check...');
    const health = await axios.get(`${BASE_URL}/healthz`);
    console.log('✅ Health:', health.status, health.data);

    // Test 2: Auth alive
    console.log('\n2️⃣ Auth alive...');
    const auth = await axios.get(`${BASE_URL}/auth/_alive`);
    console.log('✅ Auth:', auth.status, auth.data);

    // Test 3: Simple registration (no organization)
    console.log('\n3️⃣ Simple registration (no organization)...');
    const suffix = Date.now();
    const simpleUser = {
      email: `simple_${suffix}@example.com`,
      password: '123456'
    };

    try {
      const reg = await axios.post(`${BASE_URL}/auth/register`, simpleUser);
      console.log('✅ Simple registration:', reg.status, reg.data);
    } catch (error) {
      console.log('❌ Simple registration failed:', error.response?.status, error.response?.data);
    }

    // Test 4: Registration with organization
    console.log('\n4️⃣ Registration with organization...');
    const orgUser = {
      username: `orguser_${suffix}`,
      email: `org_${suffix}@example.com`,
      password: '123456',
      organization: {
        name: 'TEST_ORG',
        company_size: '1-10'
      }
    };

    try {
      const reg = await axios.post(`${BASE_URL}/auth/register`, orgUser);
      console.log('✅ Org registration:', reg.status, reg.data);
    } catch (error) {
      console.log('❌ Org registration failed:', error.response?.status, error.response?.data);
      if (error.response?.data?.error) {
        console.log('   Error:', error.response.data.error);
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

testSimple();
