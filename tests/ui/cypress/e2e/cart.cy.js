// Cart Service E2E Tests — Spring Boot Backend
// Maps to: TC-CART-001 to TC-CART-009, FR-007 to FR-010

describe('Cart Service — Auth Enforcement', () => {
  it('TC-CART-001: GET cart without token returns 401', () => {
    cy.request({ method: 'GET', url: 'http://localhost:8080/api/cart',
      failOnStatusCode: false }).its('status').should('eq', 401);
  });

  it('TC-CART-010: cart with tampered token returns 401', () => {
    cy.request({ method: 'GET', url: 'http://localhost:8080/api/cart',
      headers: { Authorization: 'Bearer eyJtampered.invalid.token' },
      failOnStatusCode: false }).its('status').should('eq', 401);
  });
});

describe('Cart Service — CRUD Operations', () => {
  beforeEach(() => { cy.login(); cy.clearCart(); });

  it('TC-CART-002: GET cart with valid token returns cart object', () => {
    cy.request({ method: 'GET', url: 'http://localhost:8080/api/cart',
      headers: { Authorization: `Bearer ${Cypress.env('authToken')}` } })
      .then(resp => {
        expect(resp.status).to.eq(200);
        expect(resp.body.items).to.be.an('array');
      });
  });

  it('TC-CART-003: add item to cart returns 201 with item in list', () => {
    cy.addToCart('prod_cypress_001', 89999, 1);
    cy.request({ method: 'GET', url: 'http://localhost:8080/api/cart',
      headers: { Authorization: `Bearer ${Cypress.env('authToken')}` } })
      .then(resp => {
        expect(resp.status).to.eq(200);
        expect(resp.body.items.length).to.be.greaterThan(0);
        expect(resp.body.total).to.be.greaterThan(0);
      });
  });

  it('TC-CART-004: adding same product twice merges quantity', () => {
    cy.addToCart('merge_test_product', 100, 1);
    cy.addToCart('merge_test_product', 100, 1);
    cy.request({ method: 'GET', url: 'http://localhost:8080/api/cart',
      headers: { Authorization: `Bearer ${Cypress.env('authToken')}` } })
      .then(resp => {
        const item = resp.body.items.find(i => i.productId === 'merge_test_product');
        expect(item).to.exist;
        expect(item.quantity).to.eq(2);
      });
  });

  it('TC-CART-005: negative quantity returns 400', () => {
    cy.request({ method: 'POST', url: 'http://localhost:8080/api/cart/items',
      headers: { Authorization: `Bearer ${Cypress.env('authToken')}`, 'Content-Type': 'application/json' },
      body: { productId: 'prod_x', price: 100, quantity: -1 },
      failOnStatusCode: false }).its('status').should('eq', 400);
  });

  it('TC-CART-007: cart total calculated correctly (100x3 + 50x2 = 400)', () => {
    cy.addToCart('item_a_total', 100, 3);
    cy.addToCart('item_b_total', 50, 2);
    cy.request({ method: 'GET', url: 'http://localhost:8080/api/cart',
      headers: { Authorization: `Bearer ${Cypress.env('authToken')}` } })
      .then(resp => { expect(resp.body.total).to.eq(400); });
  });

  it('TC-CART-009: clear cart empties items', () => {
    cy.addToCart('prod_to_clear', 500, 1);
    cy.clearCart();
    cy.request({ method: 'GET', url: 'http://localhost:8080/api/cart',
      headers: { Authorization: `Bearer ${Cypress.env('authToken')}` } })
      .then(resp => { expect(resp.body.items.length).to.eq(0); });
  });
});
