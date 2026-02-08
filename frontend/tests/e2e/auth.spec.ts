import { test, expect } from '@playwright/test';

test.describe('Authentication', () => {
  const TEST_USER_EMAIL = `test-user-${Date.now()}@example.com`;
  const TEST_USER_PASSWORD = 'testpassword123';

  // Helper function to register a user before tests
  test.beforeAll(async ({ request }) => {
    // Attempt to register a new user
    const response = await request.post('http://localhost:8000/api/v1/auth/register', {
      form: {
        username: TEST_USER_EMAIL,
        password: TEST_USER_PASSWORD,
      },
    });

    // Expect a 201 for successful registration, or 409 if already exists
    if (!response.ok() && response.status() !== 409) {
      const errorText = await response.text();
      throw new Error(`Failed to register user: ${response.status()} - ${errorText}`);
    }
  });

  test('should allow a user to log in and redirect to dashboard', async ({ page }) => {
    await page.goto('http://localhost:3000/login');

    await page.fill('input[name="email"]', TEST_USER_EMAIL);
    await page.fill('input[name="password"]', TEST_USER_PASSWORD);
    await page.click('button[type="submit"]');

    // Expect redirection to dashboard
    await expect(page).toHaveURL('http://localhost:3000/dashboard');

    // Verify that the HttpOnly access_token cookie is set (though not readable)
    // and the client-accessible user_id cookie is set.
    const cookies = await page.context().cookies();
    const accessTokenCookie = cookies.find(c => c.name === 'access_token');
    const userIdCookie = cookies.find(c => c.name === 'user_id');

    expect(accessTokenCookie).toBeDefined();
    expect(accessTokenCookie?.httpOnly).toBe(true);
    expect(accessTokenCookie?.secure).toBe(true);

    expect(userIdCookie).toBeDefined();
    expect(userIdCookie?.httpOnly).toBe(false); // Should be client-accessible
    expect(userIdCookie?.secure).toBe(true);

    // Verify basic dashboard content
    await expect(page.getByRole('heading', { name: 'Your Dashboard' })).toBeVisible();
  });

  test('should allow a logged in user to log out', async ({ page }) => {
    // First, log in the user
    await page.goto('http://localhost:3000/login');
    await page.fill('input[name="email"]', TEST_USER_EMAIL);
    await page.fill('input[name="password"]', TEST_USER_PASSWORD);
    await page.click('button[type="submit"]');
    await expect(page).toHaveURL('http://localhost:3000/dashboard');

    // Click logout button
    await page.getByRole('button', { name: 'Logout' }).click();

    // Expect redirection to login page
    await expect(page).toHaveURL('http://localhost:3000/login');

    // Verify that cookies are cleared
    const cookies = await page.context().cookies();
    const accessTokenCookie = cookies.find(c => c.name === 'access_token');
    const userIdCookie = cookies.find(c => c.name === 'user_id');

    expect(accessTokenCookie).toBeUndefined();
    expect(userIdCookie).toBeUndefined();
  });

  test('should not allow access to dashboard without login', async ({ page }) => {
    await page.goto('http://localhost:3000/dashboard');
    // Expect redirection to login page
    await expect(page).toHaveURL('http://localhost:3000/login');
  });
});
