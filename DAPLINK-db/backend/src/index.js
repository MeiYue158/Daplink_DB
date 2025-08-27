require('dotenv').config({ path: require('path').resolve(process.cwd(), '.env') });

console.log('[storage] mode =', process.env.STORAGE_MODE,
            'bucket =', process.env.S3_BUCKET,
            'region =', process.env.AWS_REGION);


require('dotenv').config();
const fs = require('fs');
const express = require('express');
const cors = require('cors');
const db = require('./db');
const filesRouter = require('./routes/files');
const authRouter = require('./routes/auth');

// Add global error handlers
process.on('uncaughtException', (err) => {
  console.error('Uncaught Exception:', err);
  process.exit(1);
});

process.on('unhandledRejection', (reason, promise) => {
  console.error('Unhandled Rejection at:', promise, 'reason:', reason);
  process.exit(1);
});

const app = express();
const PORT = process.env.PORT || 3000;

app.use(cors());
app.use(express.json());

// ===== 诊断开始 =====
console.log('[CWD]', process.cwd());
console.log('[__dirname of index.js]', __dirname);
try {
  console.log('[filesRouter typeof]', typeof filesRouter);
  console.log('[filesRouter keys]', Object.keys(filesRouter || {}));
  console.log('[files.js resolved path]', require.resolve('./routes/files'));
} catch (e) {
  console.error('[filesRouter load error]', e);
}

function printRoutes(phase) {
  const routes = [];
  (app._router?.stack || []).forEach((layer) => {
    if (layer.route && layer.route.path) {
      const methods = Object.keys(layer.route.methods).join(',').toUpperCase();
      routes.push(`${methods} ${layer.route.path}`);
    } else if (layer.name === 'router' && layer.regexp) {
      routes.push(`[MOUNT] ${layer.regexp}`);
    }
  });
  console.log(`\n[ROUTES ${phase}]`);
  routes.forEach(r => console.log(' ', r));
}

printRoutes('before /files');
app.use('/files', filesRouter);
app.use('/auth', authRouter);
console.log('[index] mounted /files');
console.log('[index] mounted /auth');

// Temporary route printer - shows all registered endpoints at startup
function printAllRoutes() {
  console.log('\n[routes] All registered endpoints:');
  const routes = [];
  
  (app._router?.stack || []).forEach((layer) => {
    if (layer.route && layer.route.path) {
      // Direct routes
      const methods = Object.keys(layer.route.methods).join(',').toUpperCase();
      routes.push(`${methods} ${layer.route.path}`);
    } else if (layer.name === 'router' && layer.regexp) {
      // Mounted routers - extract the prefix from regexp
      const prefix = layer.regexp.source.replace(/^\\\//, '/').replace(/\\\//g, '/').replace(/\(\?:\(\[\^\\\/]\+\?\)\)/g, '').replace(/\\\//g, '/');
      
      // Get routes from the mounted router
      if (layer.handle.stack) {
        layer.handle.stack.forEach((subLayer) => {
          if (subLayer.route && subLayer.route.path) {
            const methods = Object.keys(subLayer.route.methods).join(',').toUpperCase();
            const fullPath = prefix + subLayer.route.path;
            routes.push(`${methods} ${fullPath}`);
          }
        });
      }
    }
  });
  
  routes.forEach(route => console.log(`  [routes] ${route}`));
  console.log('');
}

printRoutes('after /files');
// ===== 诊断结束 =====

// 本地存储：提供静态访问（开发方便预览）
// 生产上用 S3/CDN，不建议直接暴露本地文件
if (process.env.STORAGE_MODE === 'local') {
  const uploadDir = process.env.UPLOAD_DIR || './uploads';
  fs.mkdirSync(uploadDir, { recursive: true });
  app.use('/uploads', express.static(uploadDir));
}

// 健康检查：数据库连通性
app.get('/healthz', async (_, res) => {
  try {
    await db.query('SELECT 1');
    res.json({ ok: true });
  } catch {
    res.status(500).json({ ok: false });
  }
});

// 测试接口
app.get('/ping', (_, res) => res.json({ message: 'pong' }));

// 统一错误处理
// eslint-disable-next-line no-unused-vars
app.use((err, req, res, next) => {
  console.error(err);
  res.status(500).json({ error: 'internal_error', detail: err.message });
});

app.listen(PORT, () => {
  console.log(`✅ Server running on http://localhost:${PORT}`);
  
  // Print all routes after server is fully started
  setTimeout(() => {
    printAllRoutes();
  }, 100);
}).on('error', (err) => {
  console.error('❌ Server failed to start:', err.message);
  console.error('Error details:', {
    code: err.code,
    syscall: err.syscall,
    address: err.address,
    port: err.port
  });
  process.exit(1);
});
