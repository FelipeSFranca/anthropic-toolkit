---
paths:
  - "tests/**"
---

# Test conventions

- Use standard-library `unittest`, as the existing tests do.
- Make tests deterministic and offline. Use temporary files and fake or mocked
  API responses when needed; never require an API key to run the test suite.
- Test meaningful behavior at input and output boundaries, including errors
  that would make a portfolio example misleading. Avoid tests that only mirror
  a helper's implementation.
