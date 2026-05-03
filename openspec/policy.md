## OpenSpec Policy

### Secret and Environment Variable Handling

- Agents and automation MUST NOT read secret values from `.env` files.
- Agents and automation MUST NOT inspect system or process environment variables to discover secret values.
- OpenSpec artifacts MAY document required environment variable names, such as `ANTROPIC_API_KEY`, without including real values.
- Implementation code MAY read required credentials from its runtime environment, but tests and generated examples MUST use placeholders, mocks, or explicit test-only values.
- Validation work MUST NOT depend on a real model API key being present in the local environment.
