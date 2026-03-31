// Auth Service E2E Tests — Spring Boot Backend
// Maps to: TC-AUTH-001 to TC-AUTH-007, FR-001 to FR-004

describe('Auth Service — Registration', () => {
  it('TC-AUTH-001: registers new user — status 201 with userId', () => {
    cy.request({
      method: 'POST', url: 'http://localhost:8080/api/auth/register',
      body: { email: `cy_${Date.now()}@test.com`, password: 'Test@1234', name: 'Cypress User' },
    }).then(resp => {
      expect(resp.status).to.eq(201);
      expect(resp.body).to.have.property('userId');
      expect(resp.body.userId).to.be.a('number');
    });
  });

  it('TC-AUTH-002: duplicate email returns 409', () => {
    const email = `dupe_cy_${Date.now()}@test.com`;
    cy.request({ method: 'POST', url: 'http://localhost:8080/api/auth/register',
      body: { email, password: 'Test@1234', name: 'Dupe' } });
    cy.request({ method: 'POST', url: 'http://localhost:8080/api/auth/register',
      body: { email, password: 'Test@1234', name: 'Dupe' }, failOnStatusCode: false })
      .then(resp => {
        expect(resp.status).to.eq(409);
        expect(resp.body.error).to.eq('Email already registered');
      });
  });

  it('TC-AUTH-003: short password returns 400', () => {
    cy.request({ method: 'POST', url: 'http://localhost:8080/api/auth/register',
      body: { email: `short_${Date.now()}@test.com`, password: '123', name: 'Short' },
      failOnStatusCode: false }).its('status').should('eq', 400);
  });

  it('TC-AUTH-004: missing name returns 400', () => {
    cy.request({ method: 'POST', url: 'http://localhost:8080/api/auth/register',
      body: { email: `noname_${Date.now()}@test.com`, password: 'Test@1234' },
      failOnStatusCode: false }).its('status').should('eq', 400);
  });
});

describe('Auth Service — Login', () => {
  it('TC-AUTH-005: valid login returns JWT token starting with eyJ', () => {
    cy.login();
    cy.wrap(Cypress.env('authToken'))
      .should('exist')
      .and('match', /^eyJ/);
  });

  it('TC-AUTH-006: wrong password returns 401', () => {
    cy.request({ method: 'POST', url: 'http://localhost:8080/api/auth/login',
      body: { email: 'test@smartcart.com', password: 'WRONGPASSWORD' },
      failOnStatusCode: false }).its('status').should('eq', 401);
  });

  it('TC-AUTH-007: unknown email returns 401', () => {
    cy.request({ method: 'POST', url: 'http://localhost:8080/api/auth/login',
      body: { email: 'nobody@nowhere.com', password: 'Test@1234' },
      failOnStatusCode: false }).its('status').should('eq', 401);
  });
});
