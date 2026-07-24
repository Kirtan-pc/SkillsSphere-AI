# JavaScript Technical Documentation & Interview Knowledge Base

Source: MDN Web Docs, ECMAScript Specification, Curated Technical Notes
Topic: JavaScript
Difficulty: Beginner to Advanced

---

## 1. Data Types and Type Coercion

### Primitive Types
JavaScript has 7 primitive types: `string`, `number`, `bigint`, `boolean`, `undefined`, `null`, `symbol`.
Primitives are immutable and stored by value. When you assign a primitive, you get a copy.

### Reference Types
Objects, Arrays, and Functions are reference types. Variables hold a reference (memory address) to the data, not the data itself. Assigning a reference type copies the reference, not the value.

```js
const a = { x: 1 };
const b = a;        // b holds the same reference as a
b.x = 99;
console.log(a.x);   // 99 — a and b point to the same object
```

### typeof and null gotcha
`typeof null === 'object'` is a historical bug in JavaScript that was never fixed to preserve backward compatibility. To check for null: `value === null`.

### Type Coercion
JavaScript automatically converts types in certain operations. This is called implicit coercion.
- `==` (loose equality) performs type coercion before comparing.
- `===` (strict equality) compares both value and type without coercion.
- Always prefer `===` to avoid unexpected behavior.

```js
0 == false   // true  (coercion)
0 === false  // false (no coercion)
'' == false  // true
null == undefined  // true (special case)
null === undefined // false
```

---

## 2. Closures

### What is a Closure?
A closure is a function that retains access to variables from its lexical scope (the scope in which it was defined), even after that outer scope has finished executing.

```js
function counter() {
  let count = 0; // 'count' is enclosed in the returned function
  return function() {
    count++;
    return count;
  };
}

const increment = counter();
increment(); // 1
increment(); // 2
increment(); // 3
// 'count' persists in memory because increment still references it
```

### Use Cases
- **Data privacy / encapsulation**: Variables in the closure are private.
- **Factory functions**: Create multiple instances with shared logic but private data.
- **Partial application / currying**: Fix some arguments of a function.
- **Event handlers**: Capture the environment at the time the handler is registered.

### Common Closure Pitfall (Loop + var)
```js
// Bug: all handlers log 3, not 0, 1, 2
for (var i = 0; i < 3; i++) {
  setTimeout(() => console.log(i), 100);
}

// Fix with let (block scope creates a new binding per iteration)
for (let i = 0; i < 3; i++) {
  setTimeout(() => console.log(i), 100); // logs 0, 1, 2
}
```

---

## 3. Prototypes and Inheritance

### Prototype Chain
Every JavaScript object has an internal property `[[Prototype]]` (accessible via `Object.getPrototypeOf()` or `.__proto__`). When you access a property on an object, JavaScript first checks the object itself, then walks up the prototype chain until it finds the property or reaches `null` (the end of the chain).

### Constructor Functions and prototype
```js
function Animal(name) {
  this.name = name;
}
Animal.prototype.speak = function() {
  console.log(`${this.name} makes a noise.`);
};

const dog = new Animal('Rex');
dog.speak(); // 'Rex makes a noise.' — found on Animal.prototype
```

### ES6 Class Syntax (Syntactic Sugar)
ES6 `class` is syntactic sugar over prototype-based inheritance. It does not introduce a new OOP model.

```js
class Animal {
  constructor(name) { this.name = name; }
  speak() { console.log(`${this.name} makes a noise.`); }
}

class Dog extends Animal {
  speak() { console.log(`${this.name} barks.`); }
}
```

`super()` in the child's constructor calls the parent's constructor. `super.method()` calls the parent's method.

---

## 4. this Keyword

### Rules of this (in order of precedence)
1. **new binding**: When a function is called with `new`, `this` is the newly created object.
2. **Explicit binding**: `call()`, `apply()`, `bind()` explicitly set `this`.
3. **Implicit binding**: When a function is called as a method of an object, `this` is that object.
4. **Default binding**: In non-strict mode, `this` is the global object (`window`). In strict mode, `this` is `undefined`.
5. **Arrow functions**: Arrow functions do not have their own `this`. They inherit `this` from the surrounding lexical scope.

```js
const obj = {
  name: 'Alice',
  greet: function() { console.log(this.name); }, // 'Alice'
  greetArrow: () => console.log(this.name),       // undefined (inherits from outer scope)
};
```

---

## 5. Asynchronous JavaScript

### Event Loop, Call Stack, and Task Queue
JavaScript is single-threaded. The Event Loop manages asynchronous operations:
1. **Call Stack**: Executes synchronous code LIFO (Last In, First Out).
2. **Web APIs**: Browser provides APIs (setTimeout, fetch, DOM events) that run outside the call stack.
3. **Task Queue (Macro-task queue)**: Completed callbacks from `setTimeout`, `setInterval`, DOM events wait here.
4. **Microtask Queue**: Promises (`.then`, `.catch`), `queueMicrotask`, `MutationObserver` callbacks. **Microtasks have higher priority than macro-tasks.**

The Event Loop continuously checks: if the Call Stack is empty, process all microtasks first, then one macro-task, then repeat.

```js
console.log('1');           // Sync
setTimeout(() => console.log('2'), 0); // Macro-task
Promise.resolve().then(() => console.log('3')); // Microtask
console.log('4');           // Sync
// Output: 1, 4, 3, 2
```

### Callbacks
The oldest async pattern. Pass a function to be called when async work completes. Problem: "Callback Hell" — deeply nested callbacks become unreadable.

### Promises
A Promise represents the eventual result of an async operation. It is in one of three states: `pending`, `fulfilled`, `rejected`.

```js
fetch('/api/data')
  .then(res => res.json())     // runs on success
  .then(data => console.log(data))
  .catch(err => console.error(err))  // runs on any error
  .finally(() => setLoading(false)); // always runs
```

### Async/Await
Syntactic sugar over Promises that allows writing async code that looks synchronous.

```js
async function fetchData() {
  try {
    const res = await fetch('/api/data');
    const data = await res.json();
    return data;
  } catch (err) {
    console.error(err);
  }
}
```
An `async` function always returns a Promise. `await` pauses the function's execution until the Promise settles.

### Promise Combinators
- `Promise.all([p1, p2])`: Resolves when ALL promises resolve. Rejects immediately if ANY rejects.
- `Promise.allSettled([p1, p2])`: Resolves when ALL promises settle (either resolve or reject). Never rejects.
- `Promise.race([p1, p2])`: Resolves or rejects as soon as the FIRST promise settles.
- `Promise.any([p1, p2])`: Resolves as soon as the FIRST promise fulfills. Rejects only if ALL reject.

---

## 6. Scope and Hoisting

### Scope Types
- **Global Scope**: Variables declared outside any function or block.
- **Function Scope**: Variables declared with `var` inside a function.
- **Block Scope**: Variables declared with `let` or `const` inside `{}`.

### var vs let vs const
| Feature | var | let | const |
|---------|-----|-----|-------|
| Scope | Function | Block | Block |
| Hoisted | Yes (as `undefined`) | Yes (TDZ) | Yes (TDZ) |
| Re-declarable | Yes | No | No |
| Re-assignable | Yes | Yes | No (binding) |

### Hoisting
Variable and function declarations are moved to the top of their scope before execution.
- `var` declarations are hoisted and initialized to `undefined`.
- `let` and `const` are hoisted but NOT initialized. Accessing them before declaration causes a `ReferenceError` (Temporal Dead Zone, TDZ).
- Function declarations are fully hoisted (both declaration and body).
- Function expressions (`const fn = () => {}`) are NOT hoisted.

---

## 7. ES6+ Modern Features

### Destructuring
```js
const { name, age = 25 } = user;          // Object destructuring with default
const [first, , third] = ['a', 'b', 'c']; // Array destructuring, skipping
```

### Spread and Rest Operators
```js
const arr = [...arr1, ...arr2];      // Spread: expand iterable
const merged = { ...obj1, ...obj2 }; // Spread: merge objects

function sum(...nums) { return nums.reduce((a, b) => a + b, 0); } // Rest: gather args
```

### Template Literals
```js
const msg = `Hello, ${user.name}! You have ${count} messages.`;
```

### Optional Chaining (?.) and Nullish Coalescing (??)
```js
const city = user?.address?.city; // Safe property access; returns undefined if null/undefined
const name = user.name ?? 'Guest'; // Returns right side only if left side is null or undefined
```

### Arrow Functions
- Shorter syntax.
- No own `this`, `arguments`, `super`, or `new.target`.
- Cannot be used as constructors.
- Ideal for callbacks.

### Modules (ESM)
```js
// Named export
export const add = (a, b) => a + b;
// Default export
export default class MyClass {}

// Import
import MyClass, { add } from './module.js';
```

---

## 8. Array Methods (Critical for Interviews)

```js
const nums = [1, 2, 3, 4, 5];

// map: transform each element, returns new array
nums.map(n => n * 2); // [2, 4, 6, 8, 10]

// filter: keep elements matching predicate
nums.filter(n => n % 2 === 0); // [2, 4]

// reduce: accumulate to single value
nums.reduce((acc, n) => acc + n, 0); // 15

// find: first element matching predicate
nums.find(n => n > 3); // 4

// some: true if at least one matches
nums.some(n => n > 4); // true

// every: true if all match
nums.every(n => n > 0); // true

// flat / flatMap
[[1, 2], [3, 4]].flat(); // [1, 2, 3, 4]
nums.flatMap(n => [n, n * 2]); // [1,2, 2,4, 3,6, ...]
```

---

## 9. Object Methods

```js
Object.keys(obj)       // ['key1', 'key2']
Object.values(obj)     // ['val1', 'val2']
Object.entries(obj)    // [['key1', 'val1'], ['key2', 'val2']]
Object.assign({}, obj) // Shallow clone
Object.freeze(obj)     // Make object immutable (shallow)
Object.create(proto)   // Create object with specific prototype
```

---

## 10. Event Delegation

Event delegation is a pattern where you attach a single event listener to a parent element to handle events from many child elements, leveraging event bubbling.

```js
document.getElementById('list').addEventListener('click', (event) => {
  if (event.target.tagName === 'LI') {
    console.log('Clicked item:', event.target.textContent);
  }
});
```

Benefits: More memory-efficient, works with dynamically added elements.

### Event Propagation
1. **Capturing phase**: Event travels from root down to target.
2. **Target phase**: Event reaches the target element.
3. **Bubbling phase**: Event bubbles up from target to root.
`stopPropagation()` prevents further propagation. `preventDefault()` prevents the default browser action (e.g., form submission, link navigation).

---

## 11. Common Interview Questions

**Q: What is the difference between == and ===?**
A: `==` performs type coercion before comparison (loose equality). `===` compares both value and type without coercion (strict equality). Always use `===` to avoid subtle bugs.

**Q: Explain closure with an example.**
A: A closure is a function that remembers the variables from its outer scope even after the outer function has returned. A classic example is a counter function that returns an increment function — the inner function closes over the `count` variable.

**Q: What is the Event Loop?**
A: JavaScript is single-threaded. The event loop manages the call stack, microtask queue (Promises), and macro-task queue (setTimeout). When the call stack is empty, the event loop processes all microtasks first, then one macro-task, then repeats.

**Q: What is the difference between null and undefined?**
A: `undefined` means a variable has been declared but not assigned a value. `null` is an explicit assignment representing "no value" or "empty". `typeof null` is `'object'` (a historical bug). `null == undefined` is `true`, but `null === undefined` is `false`.

**Q: What is a Promise and its states?**
A: A Promise is an object representing the eventual completion or failure of an async operation. It has three states: `pending` (initial), `fulfilled` (operation succeeded), and `rejected` (operation failed). Once settled, a Promise cannot change state.

**Q: What is the difference between var, let and const?**
A: `var` is function-scoped and hoisted as `undefined`. `let` and `const` are block-scoped and in the Temporal Dead Zone before declaration. `const` prevents re-assignment of the binding (though the object it points to can still be mutated).
