const axios = require('axios');

const BASE_URL = 'http://localhost:3000';

async function testCompleteRegistration() {
  try {
    console.log('🧪 Testing Complete Registration System...\n');

    // Test 1: Health check
    console.log('1️⃣ Health check...');
    const health = await axios.get(`${BASE_URL}/healthz`);
    console.log('✅ Health check OK:', health.status, health.data);

    // Test 2: Auth alive
    console.log('\n2️⃣ Auth alive...');
    const auth = await axios.get(`${BASE_URL}/auth/_alive`);
    console.log('✅ Auth alive OK:', auth.status, auth.data);

    // Test 3: Complete registration with all fields
    console.log('\n3️⃣ Complete registration with all fields...');
    const suffix = Date.now();
    const completeUser = {
      username: `complete_${suffix}`,
      email: `complete_${suffix}@example.com`,
      password: '123456',
      phone: `+1-555-${suffix.toString().slice(-4)}`,
      birthday: '1990-01-01',
      role_title: 'Dentist',
      organization: {
        name: 'Complete Dental Clinic',
        company_size: '11-50'
      }
    };

    try {
      const reg = await axios.post(`${BASE_URL}/auth/register`, completeUser);
      console.log('✅ Complete registration:', reg.status, reg.data);
      
      // Test 4: Login with complete user
      console.log('\n4️⃣ Login with complete user...');
      const loginData = {
        identifier: completeUser.email,
        password: completeUser.password
      };
      
      const login = await axios.post(`${BASE_URL}/auth/login`, loginData);
      console.log('✅ Login successful:', login.status, login.data);
      
    } catch (error) {
      console.log('❌ Complete registration failed:', error.response?.status);
      if (error.response?.data) {
        console.log('Response data:', error.response.data);
      }
    }

    // Test 5: Minimal registration (only required fields)
    console.log('\n5️⃣ Minimal registration (only required fields)...');
    const suffix2 = Date.now() + 1;
    const minimalUser = {
      email: `minimal_${suffix2}@example.com`,
      password: '123456'
      // No username, phone, birthday - should be auto-generated
    };

    try {
      const reg = await axios.post(`${BASE_URL}/auth/register`, minimalUser);
      console.log('✅ Minimal registration:', reg.status, reg.data);
    } catch (error) {
      console.log('❌ Minimal registration failed:', error.response?.status);
      if (error.response?.data) {
        console.log('Response data:', error.response.data);
      }
    }

    // Test 6: Registration with custom phone and birthday
    console.log('\n6️⃣ Registration with custom phone and birthday...');
    const suffix3 = Date.now() + 2;
    const customUser = {
      username: `custom_${suffix3}`,
      email: `custom_${suffix3}@example.com`,
      password: '123456',
      phone: `+1-555-${suffix3.toString().slice(-4)}`,
      birthday: '1985-06-15'
    };

    try {
      const reg = await axios.post(`${BASE_URL}/auth/register`, customUser);
      console.log('✅ Custom registration:', reg.status, reg.data);
    } catch (error) {
      console.log('❌ Custom registration failed:', error.response?.status);
      if (error.response?.data) {
        console.log('Response data:', error.response.data);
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

testCompleteRegistration();
