require('dotenv').config();
const { S3Client, PutObjectCommand } = require('@aws-sdk/client-s3');

(async () => {
  try {
    const s3 = new S3Client({
      region: process.env.AWS_REGION,
      credentials: {
        accessKeyId: process.env.AWS_ACCESS_KEY_ID,
        secretAccessKey: process.env.AWS_SECRET_ACCESS_KEY,
      },
    });

    const Bucket = process.env.S3_BUCKET;
    const Key = `smoke/${Date.now()}.txt`;

    await s3.send(new PutObjectCommand({
      Bucket,
      Key,
      Body: Buffer.from('hello from smoke test'),
      ContentType: 'text/plain',
    }));

    console.log('✅ S3 smoke OK:', { Bucket, Key });
  } catch (e) {
    console.error('❌ S3 smoke FAIL:', e);
  }
})();
