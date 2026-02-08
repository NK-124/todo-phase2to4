// [T010] E2E tests for the chat interface

import { test, expect } from '@playwright/test';

test.describe('Chat Interface E2E Tests', () => {
  test('should display chat page and send a message', async ({ page }) => {
    // Navigate to the chat page (assuming it's at /chat)
    await page.goto('/chat');

    // Expect the chat title to be visible
    await expect(page.locator('h1', { hasText: 'Gemini Chatbot' })).toBeVisible();

    // Type a message into the input field
    const chatInput = page.getByPlaceholder('Type your message...');
    await expect(chatInput).toBeVisible();
    await chatInput.fill('Hello Gemini, how are you?');

    // Click the send button
    await page.getByRole('button', { name: 'Send' }).click();

    // Expect the user's message to appear in the chat window
    await expect(page.locator('p', { hasText: 'Hello Gemini, how are you?' })).toBeVisible();

    // Expect a mock model response to appear
    await expect(page.locator('p', { hasText: 'You said: "Hello Gemini, how are you?". (This is a mock response)' })).toBeVisible();

    // Verify loading indicator disappears
    await expect(page.locator('p', { hasText: 'Thinking...' })).not.toBeVisible();
  });
});
