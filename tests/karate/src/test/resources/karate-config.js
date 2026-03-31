function fn() {
  var env = karate.env || 'local';
  var config = {
    baseUrl: 'http://localhost:8080',
    aiUrl:   'http://localhost:8000',
    testEmail: 'test@smartcart.com',
    testPassword: 'Test@1234'
  };
  if (env === 'ci') {
    config.baseUrl = 'http://localhost:8080';
    config.aiUrl   = 'http://localhost:8000';
  }
  karate.configure('connectTimeout', 8000);
  karate.configure('readTimeout', 10000);
  return config;
}
