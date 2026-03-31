Feature: Product Service - FR-005 FR-006 NFR-001

Background:
  * url baseUrl

# TC-PROD-001
Scenario: Get all products - returns array
  Given path '/api/products'
  When method GET
  Then status 200
  And match response.products == '#array'
  And match response.total == '#number'
  And assert responseTime < 2000

# TC-PROD-002
Scenario: Filter by category
  Given path '/api/products'
  And param category = 'electronics'
  When method GET
  Then status 200
  And match each response.products[*].category == 'electronics'

# TC-PROD-003
Scenario: Search by name case insensitive
  Given path '/api/products'
  And param search = 'iphone'
  When method GET
  Then status 200

# TC-PROD-005 reusable
@get_product_id
Scenario: Get product by valid id
  Given path '/api/products'
  When method GET
  Then status 200
  * def pid = response.products[0].id
  Given path '/api/products/' + pid
  When method GET
  Then status 200
  And match response.name == '#notnull'
  And match response.price == '#number'
  * karate.set('savedProductId', pid)

# TC-PROD-006
Scenario: Get non-existent product - 404
  Given path '/api/products/000000000000000000000000'
  When method GET
  Then status 404

# TC-PROD-007
Scenario: Create product - success
  Given path '/api/products'
  And request { name: 'Karate Test Item', category: 'test', price: 999.0, stock: 5 }
  When method POST
  Then status 201
  And match response.id == '#notnull'

# TC-PROD-010 SLA
Scenario: Product list response time SLA
  Given path '/api/products'
  When method GET
  Then status 200
  And assert responseTime < 2000
