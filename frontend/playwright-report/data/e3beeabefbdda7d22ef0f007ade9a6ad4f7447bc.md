# Page snapshot

```yaml
- generic [active] [ref=e1]:
  - generic [ref=e3]:
    - heading "Sign in to your account" [level=2] [ref=e5]
    - generic [ref=e6]:
      - generic [ref=e7]:
        - generic [ref=e8]: Email address
        - textbox "Email address" [ref=e9]: test-user-1770363548877@example.com
      - generic [ref=e10]:
        - generic [ref=e11]: Password
        - textbox "Password" [ref=e12]: testpassword123
      - paragraph [ref=e13]: Field required
      - button "Sign in" [ref=e15]
    - link "Don't have an account? Sign up" [ref=e17]:
      - /url: /signup
  - button "Open Next.js Dev Tools" [ref=e23] [cursor=pointer]:
    - img [ref=e24]
  - alert [ref=e29]
```