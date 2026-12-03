import assert from "node:assert/strict";
import { readdir, readFile } from "node:fs/promises";
import { join } from "node:path";
import { test } from "node:test";

test("built client assets contain no Clerk secret names or key values", async () => {
  const directory = ".next/static";
  const entries = await readdir(directory, { recursive: true, withFileTypes: true });
  const files = entries.filter((entry) => entry.isFile());
  assert.ok(files.length > 0, "Build the Next.js client assets before running this test.");
  for (const entry of files) {
    const path = join(entry.parentPath, entry.name);
    const contents = await readFile(path, "utf8");
    assert.ok(!/CLERK_SECRET_KEY|sk_(?:test|live)_[a-zA-Z0-9_-]+/.test(contents), `Clerk secret marker in ${path}`);
  }
});
