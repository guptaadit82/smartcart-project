Feature: Cart Service - FR-007 FR-008 FR-009 FR-010

Background:
  * url baseUrl
  * def loginResult = call read('auth.feature@login_and_capture')
  * def token = loginResult.authToken
  * def auth = 'Bearer ' + token
  * header Authorization = auth
  * path '/api/cart'
  * method DELETE

# TC-CART-001
Scenario: Get cart without token - 401
  Given url baseUrl + '/api/cart'
  When method GET
  Then status 401

# TC-CART-002
Scenario: Get cart with valid token - 200
  Given path '/api/cart'
  And header Authorization = auth
  When method GET
  Then status 200
  And match response.items == '#array'

# TC-CART-003
Scenario: Add item to cart - success
  Given path '/api/cart/items'
  And header Authorization = auth
  And request { productId: 'prod_001', productName: 'iPhone 15', price: 89999.0, quantity: 1 }
  When method POST
  Then status 201
  And match response.items[0].productId == 'prod_001'

# TC-CART-004
Scenario: Add same product twice - merges quantity
  Given path '/api/cart/items'
  And header Authorization = auth
  And request { productId: 'merge_prod', productName: 'Merge Test', price: 100.0, quantity: 1 }
  When method POST
  Then status 201
  Given path '/api/cart/items'
  And header Authorization = auth
  And request { productId: 'merge_prod', productName: 'Merge Test', price: 100.0, quantity: 1 }
  When method POST
  Then status 201
  Given path '/api/cart'
  And header Authorization = auth
  When method GET
  Then status 200
  * def mergeItem = karate.filter(response.items, function(x){ return x.productId == 'merge_prod' })[0]
  And match mergeItem.quantity == 2

# TC-CART-005
Scenario: Add item negative quantity - 400
  Given path '/api/cart/items'
  And header Authorization = auth
  And request { productId: 'prod_x', price: 100.0, quantity: -1 }
  When method POST
  Then status 400
  And match response.error contains 'Quantity'

# TC-CART-007
Scenario: Cart total calculation correct
  Given path '/api/cart/items'
  And header Authorization = auth
  And request { productId: 'item_a', productName: 'Item A', price: 100.0, quantity: 3 }
  When method POST
  Given path '/api/cart/items'
  And header Authorization = auth
  And request { productId: 'item_b', productName: 'Item B', price: 50.0, quantity: 2 }
  When method POST
  Given path '/api/cart'
  And header Authorization = auth
  When method GET
  Then status 200
  And match response.total == 400.0
