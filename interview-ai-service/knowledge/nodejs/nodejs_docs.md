# Node.js Technical Documentation & Interview Knowledge Base

Source: Official Node.js Documentation (nodejs.org), MDN Web Docs, Curated Technical Notes
Topic: Node.js
Difficulty: Beginner to Advanced

---

## 1. What is Node.js?

Node.js is an open-source, cross-platform JavaScript runtime environment built on Chrome's V8 JavaScript engine. It allows developers to run JavaScript on the server side. Its key characteristic is a **non-blocking, event-driven I/O model** that makes it lightweight and efficient for data-intensive, real-time applications.

### Key Characteristics
- **Single-threaded**: One main thread runs the Event Loop.
- **Non-blocking I/O**: I/O operations (file system, network) are handled asynchronously.
- **Event-driven**: Program flow is driven by events (I/O completion, timers, messages).
- **V8 Engine**: Google's high-performance JS compiler (JIT compilation).
- **npm ecosystem**: Access to millions of open-source packages.

---

## 2. The Event Loop (Node.js Specifics)

The Node.js Event Loop is the core mechanism that enables non-blocking I/O. Unlike the browser's Event Loop, Node.js has multiple phases.

### Event Loop Phases (Order)
1. **timers**: Executes `setTimeout()` and `setInterval()` callbacks.
2. **pending callbacks**: Executes I/O callbacks deferred from the previous loop iteration.
3. **idle, prepare**: Internal use only.
4. **poll**: Retrieves new I/O events; executes I/O callbacks. The loop may block here if there are no timers.
5. **check**: Executes `setImmediate()` callbacks.
6. **close callbacks**: Executes close event callbacks (e.g., `socket.on('close', ...)`).

Between each phase, Node.js processes the **microtask queue** (`process.nextTick()` first, then Promises).

### process.nextTick() vs setImmediate()
- `process.nextTick()`: Runs at the end of the current operation, before the Event Loop moves to the next phase. Has the highest priority (even before Promises).
- `setImmediate()`: Runs in the `check` phase of the Event Loop, after I/O events.
- `setTimeout(fn, 0)`: Runs in the `timers` phase on the next iteration. May run before or after `setImmediate` depending on context.

---

## 3. Module System

### CommonJS (CJS)
The original Node.js module system. Uses `require()` and `module.exports`. Modules are loaded **synchronously**.

```js
// Exporting
module.exports = { add, subtract };
// or
exports.add = add;

// Importing
const { add } = require('./math');
```

### ES Modules (ESM)
The modern standard. Uses `import` and `export`. Modules are loaded **asynchronously**. Requires `"type": "module"` in `package.json` or `.mjs` file extension.

```js
export const add = (a, b) => a + b;
import { add } from './math.js';
```

### Module Caching
When you `require()` a module, Node.js caches it. Subsequent `require()` calls for the same module return the cached version without re-executing the module file.

---

## 4. Streams

Streams are objects that allow reading or writing data chunk by chunk, rather than loading everything into memory at once. This is critical for performance when working with large files or network data.

### Types of Streams
- **Readable**: Source of data. e.g., `fs.createReadStream()`, HTTP request object.
- **Writable**: Destination for data. e.g., `fs.createWriteStream()`, HTTP response object.
- **Duplex**: Both Readable and Writable. e.g., TCP socket.
- **Transform**: A Duplex stream that transforms data as it passes through. e.g., `zlib.createGzip()`.

### Piping
The most common pattern: pipe a Readable to a Writable.
```js
const fs = require('fs');
const zlib = require('zlib');

// Efficiently compress a file without loading it entirely into memory
fs.createReadStream('input.txt')
  .pipe(zlib.createGzip())
  .pipe(fs.createWriteStream('input.txt.gz'));
```

### Backpressure
When the Writable stream cannot consume data as fast as the Readable stream produces it, a backpressure situation occurs. `pipe()` handles backpressure automatically by pausing the Readable when the Writable's internal buffer is full.

---

## 5. The fs (File System) Module

```js
const fs = require('fs');
const fsPromises = require('fs/promises'); // Promise-based API

// Asynchronous (callback)
fs.readFile('file.txt', 'utf-8', (err, data) => {
  if (err) throw err;
  console.log(data);
});

// Promise-based
const data = await fsPromises.readFile('file.txt', 'utf-8');
await fsPromises.writeFile('output.txt', data);

// Synchronous (blocks the event loop — avoid in servers)
const dataSync = fs.readFileSync('file.txt', 'utf-8');
```

---

## 6. HTTP Module and Express.js

### Native http Module
```js
const http = require('http');

const server = http.createServer((req, res) => {
  res.writeHead(200, { 'Content-Type': 'application/json' });
  res.end(JSON.stringify({ message: 'Hello World' }));
});

server.listen(3000, () => console.log('Server running on port 3000'));
```

### Express.js
Express is a minimal, flexible Node.js web framework. It provides a robust set of features for web and API applications.

```js
const express = require('express');
const app = express();

app.use(express.json()); // Parse JSON request bodies

// Route definition
app.get('/users/:id', async (req, res) => {
  try {
    const user = await User.findById(req.params.id);
    if (!user) return res.status(404).json({ error: 'Not found' });
    res.json(user);
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

app.listen(3000);
```

### Middleware
Middleware functions have access to `req`, `res`, and the `next()` function. They can execute any code, modify req/res, end the request-response cycle, or call the next middleware.

```js
// Logger middleware
app.use((req, res, next) => {
  console.log(`${req.method} ${req.url}`);
  next(); // Pass control to the next middleware
});

// Error-handling middleware (4 arguments)
app.use((err, req, res, next) => {
  res.status(500).json({ error: err.message });
});
```

---

## 7. Error Handling

### Synchronous Errors
Use try-catch blocks.

### Asynchronous Errors
- **Callbacks**: Always check the first argument (error-first callback pattern): `(err, data) => { if(err) { ... } }`.
- **Promises**: `.catch()` or try-catch with `async/await`.
- **Unhandled Rejections**: Listen for `process.on('unhandledRejection', ...)`.
- **Uncaught Exceptions**: Listen for `process.on('uncaughtException', ...)`. This is a last resort — the process state may be corrupt, so it is best to log and exit.

---

## 8. Environment Variables and Configuration

```js
// Load from .env file using the 'dotenv' package
require('dotenv').config();

const port = process.env.PORT || 3000;
const mongoUri = process.env.MONGO_URI;
```

**Never hardcode secrets**. Use environment variables for DB URIs, API keys, JWT secrets. Add `.env` to `.gitignore`.

---

## 9. Worker Threads

By default, Node.js is single-threaded. For CPU-intensive tasks (image processing, complex calculations) that would block the Event Loop, use Worker Threads.

```js
const { Worker, isMainThread, parentPort } = require('worker_threads');

if (isMainThread) {
  const worker = new Worker(__filename);
  worker.on('message', (result) => console.log('Result:', result));
  worker.postMessage({ data: 'heavy task' });
} else {
  parentPort.on('message', (msg) => {
    // Perform CPU-intensive work here
    parentPort.postMessage('done');
  });
}
```

Worker Threads share memory via `SharedArrayBuffer` and `Atomics`.

---

## 10. Security Best Practices

- **Input Validation**: Validate and sanitize all user input (use `express-validator`, `joi`, or `zod`).
- **SQL/NoSQL Injection**: Use parameterized queries or ORM/ODM. Sanitize MongoDB queries to prevent operator injection.
- **Rate Limiting**: Use `express-rate-limit` to prevent brute-force and DDoS attacks.
- **Helmet**: Use the `helmet` middleware to set secure HTTP headers.
- **CORS**: Configure CORS properly to only allow trusted origins.
- **JWT**: Use short expiry times. Store tokens in `httpOnly` cookies, not `localStorage`.
- **bcrypt**: Never store plain-text passwords. Use `bcrypt` to hash passwords.
- **Dependency Auditing**: Regularly run `npm audit` to check for known vulnerabilities.

---

## 11. Performance Best Practices

- **Cluster Module**: Spawn one Node.js process per CPU core to utilize multi-core systems.
- **Caching**: Use Redis to cache frequently accessed data (session data, DB query results).
- **Async/Await over sync APIs**: Never use synchronous `fs` operations in a server. They block the event loop.
- **Compression**: Use `compression` middleware to gzip HTTP responses.
- **Connection Pooling**: Reuse database connections instead of creating a new one per request.
- **Proper Error Handling**: Unhandled errors can crash the server or leak memory.

---

## 12. Common Interview Questions

**Q: What is the Event Loop in Node.js?**
A: The Event Loop is Node.js's mechanism for handling asynchronous operations. It cycles through phases (timers, I/O callbacks, poll, check) and processes callbacks from a queue. This allows Node.js to perform non-blocking I/O despite being single-threaded, by offloading operations to the OS/thread pool and executing callbacks when they complete.

**Q: How does Node.js handle concurrent requests if it is single-threaded?**
A: Node.js's single thread runs the Event Loop. When an I/O operation (database query, network call) is initiated, Node.js hands it off to the operating system or libuv thread pool and immediately moves on to handle the next request. When the I/O completes, the callback is queued and executed by the Event Loop. This makes it highly concurrent for I/O-bound tasks.

**Q: What is the difference between process.nextTick() and setImmediate()?**
A: `process.nextTick()` callbacks are executed before the Event Loop moves to the next phase (highest priority, even before Promise microtasks). `setImmediate()` runs in the check phase of the Event Loop, after I/O events of the current iteration. Use `setImmediate()` if you don't want to starve the I/O Event Loop.

**Q: What are Streams and why use them?**
A: Streams process data in chunks instead of loading everything into memory. They are essential for handling large files (video, logs) or network responses efficiently. Node.js Streams use backpressure to prevent the consumer from being overwhelmed by the producer.

**Q: What is Middleware in Express?**
A: Middleware are functions that execute sequentially in the request-response cycle. They have access to `req`, `res`, and `next`. They are used for logging, authentication, parsing request bodies, error handling, etc. Order matters — middleware is executed in the order it is registered.

**Q: How do you handle errors in async/await in Express?**
A: Wrap async route handlers in a try-catch block. Alternatively, create a higher-order `asyncHandler` wrapper that catches errors from async functions and passes them to `next(err)`, which triggers Express's error-handling middleware.
