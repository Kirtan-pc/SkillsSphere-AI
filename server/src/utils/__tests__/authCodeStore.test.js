import { describe, it } from "node:test";
import assert from "node:assert/strict";
import { generateAuthCode, consumeAuthCode } from "../authCodeStore.js";

describe("authCodeStore", () => {
  it("generates a unique auth code", async () => {
    const code1 = await generateAuthCode("user123", "192.168.1.1");
    const code2 = await generateAuthCode("user123", "192.168.1.1");

    assert.equal(typeof code1, "string");
    assert.equal(code1.length, 36);
    assert.notEqual(code1, code2);
  });

  it("returns userId when consuming a valid code from the same IP", async () => {
    const code = await generateAuthCode("user456", "10.0.0.1");
    const userId = await consumeAuthCode(code, "10.0.0.1");

    assert.equal(userId, "user456");
  });

  it("rejects consumption from a different IP", async () => {
    const code = await generateAuthCode("user456", "10.0.0.1");
    const userId = await consumeAuthCode(code, "203.0.113.5");

    assert.equal(userId, null);
  });

  it("returns null when consuming a bogus code", async () => {
    const result = await consumeAuthCode("bogus-code-123");

    assert.equal(result, null);
  });

  it("deletes code after first consumption", async () => {
    const code = await generateAuthCode("user789", "10.0.0.1");
    await consumeAuthCode(code, "10.0.0.1");

    const secondAttempt = await consumeAuthCode(code, "10.0.0.1");
    assert.equal(secondAttempt, null);
  });

  it("generates unique codes for different users", async () => {
    const code1 = await generateAuthCode("user111", "10.0.0.1");
    const code2 = await generateAuthCode("user222", "10.0.0.2");

    assert.notEqual(code1, code2);

    assert.equal(await consumeAuthCode(code1, "10.0.0.1"), "user111");
    assert.equal(await consumeAuthCode(code2, "10.0.0.2"), "user222");
  });
});
