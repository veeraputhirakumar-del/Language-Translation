const { createProxyMiddleware } = require('http-proxy-middleware');

module.exports = function(app) {
  console.log('Setting up proxy middleware for /api -> http://localhost:5001');
  
  app.use(
    '/api',
    createProxyMiddleware({
      target: 'http://localhost:5001', // Backend server URL - updated to Flask server port
      changeOrigin: true,
      logLevel: 'debug',
      onProxyReq: (proxyReq, req, res) => {
        console.log(`🔄 Proxying ${req.method} ${req.path} to backend`);
        console.log(`   Target: http://localhost:5001${req.path}`);
        console.log(`   Headers:`, req.headers);
        if (req.body) {
          console.log(`   Body:`, req.body);
        }
      },
      onProxyRes: (proxyRes, req, res) => {
        console.log(`Backend responded with status ${proxyRes.statusCode}`);
      },
      onError: (err, req, res) => {
        console.error('Proxy Error:', err);
        if (!res.headersSent) {
          res.status(500).json({
            error: 'Proxy error',
            message: 'Backend server may be down',
            details: err.message
          });
        }
      },
    })
  );
};
