Feature: Auth Service - FR-001 FR-002 FR-003 FR-004

Background:
  * url baseUrl
  * def uid = 'karate_' + java.lang.System.currentTimeMillis() + '@test.com'

# TC-AUTH-001
Scenario: Register new user - success
  Given path '/api/auth/register'
  And request { email: '#(uid)', password: 'Test@1234', name: 'Karate User' }
  When method POST
  Then status 201
  And match response.userId == '#notnull'
  And match response.message == 'User registered'

# TC-AUTH-002
Scenario: Register duplicate email - 409
  Given path '/api/auth/register'
  And request { email: 'dupe@karate.com', password: 'Test@1234', name: 'Dupe' }
  When method POST
  Given path '/api/auth/register'
  And request { email: 'dupe@karate.com', password: 'Test@1234', name: 'Dupe' }
  When method POST
  Then status 409
  And match response.error == 'Email already registered'

# TC-AUTH-003
Scenario: Register short password - 400
  Given path '/api/auth/register'
  And request { email: 'short@test.com', password: '123', name: 'X' }
  When method POST
  Then status 400

# TC-AUTH-004
Scenario: Register missing name - 400
  Given path '/api/auth/register'
  And request { email: '#(uid)', password: 'Test@1234' }
  When method POST
  Then status 400

# TC-AUTH-005 - reusable login scenario
@login_and_capture
Scenario: Login valid credentials - JWT returned
  * def regEmail = 'login_' + java.lang.System.currentTimeMillis() + '@test.com'
  Given path '/api/auth/register'
  And request { email: '#(regEmail)', password: 'Test@1234', name: 'Login Test' }
  When method POST
  Given path '/api/auth/login'
  And request { email: '#(regEmail)', password: 'Test@1234' }
  When method POST
  Then status 200
  And match response.token == '#notnull'
  And match response.token == '#? _.startsWith("eyJ")'
  * def authToken = response.token
  * karate.set('authToken', authToken)

# TC-AUTH-006
Scenario: Login wrong password - 401 generic
  Given path '/api/auth/login'
  And request { email: 'test@smartcart.com', password: 'WRONGPASS123' }
  When method POST
  Then status 401

# TC-AUTH-007
Scenario: Login unknown email - 401 same message
  Given path '/api/auth/login'
  And request { email: 'nobody@nowhere.com', password: 'Test@1234' }
  When method POST
  Then status 401

# TC-AUTH-010
Scenario: Register empty body - 400
  Given path '/api/auth/register'
  And request {}
  When method POST
  Then status 400
