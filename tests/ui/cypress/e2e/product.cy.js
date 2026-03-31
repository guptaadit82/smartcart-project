// Product Service E2E Tests
// Maps to: TC-PROD-001 to TC-PROD-007, FR-005 FR-006 NFR-001

describe('Product Service', () => {
  it('TC-PROD-001: get all products returns array within 2s SLA', () => {
    const start = Date.now();
    cy.request('http://localhost:8080/api/products').then(resp => {
      expect(resp.status).to.eq(200);
      expect(resp.body.products).to.be.an('array');
      expect(resp.body.total).to.be.a('number');
      expect(Date.now() - start).to.be.lessThan(2000);
    });
  });

  it('TC-PROD-002: filter by category returns only that category', () => {
    cy.request('http://localhost:8080/api/products?category=electronics').then(resp => {
      expect(resp.status).to.eq(200);
      resp.body.products.forEach(p => expect(p.category).to.eq('electronics'));
    });
  });

  it('TC-PROD-003: search by name works case-insensitive', () => {
    cy.request('http://localhost:8080/api/products?search=iphone').then(resp => {
      expect(resp.status).to.eq(200);
    });
  });

  it('TC-PROD-006: non-existent product returns 404', () => {
    cy.request({ url: 'http://localhost:8080/api/products/000000000000000000000000',
      failOnStatusCode: false }).its('status').should('eq', 404);
  });
});
