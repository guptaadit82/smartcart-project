Cypress.Commands.add('login', (email = 'test@smartcart.com', password = 'Test@1234') => {
  cy.request({ method: 'POST', url: 'http://localhost:8080/api/auth/login', body: { email, password } })
    .then(resp => { expect(resp.status).to.eq(200); Cypress.env('authToken', resp.body.token); });
});
Cypress.Commands.add('clearCart', () => {
  cy.request({ method: 'DELETE', url: 'http://localhost:8080/api/cart',
    headers: { Authorization: `Bearer ${Cypress.env('authToken')}` }, failOnStatusCode: false });
});
Cypress.Commands.add('addToCart', (productId, price, qty = 1) => {
  cy.request({ method: 'POST', url: 'http://localhost:8080/api/cart/items',
    headers: { Authorization: `Bearer ${Cypress.env('authToken')}` },
    body: { productId, productName: 'Test Product', price, quantity: qty } })
    .its('status').should('eq', 201);
});
