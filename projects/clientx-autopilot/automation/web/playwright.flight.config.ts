import { defineConfig, devices } from '@playwright/test';

// Cases for the Wright Flight console and its 1930s biplane landing game. Same BDD layer as the other
// suites (support/bdd.ts): specs/<id>.md is the source, tests-flight/<id>.spec.ts is its implementation.
// The app is static files (FLIGHT_DIR); pages/flight.ts serves them itself, with `hosted` reproducing the
// artifact host's media rules. Cockpit cases open the page with ?test=1, which keeps every game rule but
// runs game time faster and draws at lower resolution, so software GL finishes a whole approach.
export default defineConfig({
  testDir: './tests-flight',
  fullyParallel: false,
  workers: 1,
  retries: Number(process.env.RETRIES || 0),
  timeout: 360_000,
  expect: { timeout: 20_000 },
  reporter: [['list'], ['json', { outputFile: 'test-results/flight-report.json' }]],
  use: {
    actionTimeout: 15_000,
    trace: 'retain-on-failure', screenshot: 'only-on-failure',
    ...devices['Desktop Chrome'], viewport: { width: 1440, height: 860 },
    launchOptions: { executablePath: process.env.CHROME_PATH || undefined, args: ['--use-angle=swiftshader'] },
  },
  projects: [{ name: 'desktop-chromium' }],
});
