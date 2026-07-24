# React Technical Documentation & Interview Knowledge Base

Source: Official React Documentation (react.dev), MDN Web Docs, Curated Technical Notes
Topic: React
Difficulty: Beginner to Advanced

---

## 1. Components

### What is a React Component?
A React component is a self-contained, reusable piece of UI logic that returns React elements describing what should appear on the screen. Components let you split the UI into independent, reusable pieces and think about each piece in isolation.

There are two types of components:
- **Function Components**: Plain JavaScript functions that accept props and return JSX. They are the modern standard.
- **Class Components**: ES6 classes that extend `React.Component` and implement a `render()` method. They are the legacy standard.

```jsx
// Function Component
function Greeting({ name }) {
  return <h1>Hello, {name}!</h1>;
}

// Class Component (legacy)
class Greeting extends React.Component {
  render() {
    return <h1>Hello, {this.props.name}!</h1>;
  }
}
```

### Component Composition
React encourages building UIs from small, composable units. A component can render other components, creating a tree structure. The top-level component is typically called the root.

### Controlled vs Uncontrolled Components
- **Controlled**: Form elements whose value is driven by React state (`useState`). The component fully controls the input value.
- **Uncontrolled**: Form elements that manage their own internal state via the DOM. Accessed using `useRef`.

### Pure Components
A pure component always returns the same output given the same input (props and state). React's `React.memo` for function components and `React.PureComponent` for class components implement shallow comparison to avoid unnecessary re-renders.

---

## 2. JSX (JavaScript XML)

### What is JSX?
JSX is a syntax extension to JavaScript that looks like HTML. It is NOT valid JavaScript — it must be compiled by tools like Babel or SWC into `React.createElement()` calls.

```jsx
// JSX
const element = <h1 className="title">Hello World</h1>;

// Compiled JavaScript equivalent
const element = React.createElement("h1", { className: "title" }, "Hello World");
```

### Key JSX Rules
1. **Single Root Element**: A component must return a single root element. Use `<>...</>` (React Fragment) to wrap multiple elements without adding extra DOM nodes.
2. **className, not class**: Use `className` for CSS classes because `class` is a reserved keyword in JavaScript.
3. **Curly Braces for Expressions**: Embed any JavaScript expression inside `{}`. You can use variables, function calls, ternary operators, etc.
4. **Self-closing Tags**: All tags must be closed, e.g., `<img />`, `<br />`.
5. **camelCase Properties**: HTML attributes use camelCase in JSX (e.g., `onClick`, `onChange`, `tabIndex`).

### JSX and Lists
When rendering lists, each item must have a unique `key` prop. Keys help React identify which items have changed, been added, or removed.

```jsx
const items = ['Apple', 'Banana', 'Cherry'];
return (
  <ul>
    {items.map((item, index) => (
      <li key={item}>{item}</li>  // Prefer stable IDs over index as key
    ))}
  </ul>
);
```

Using array indices as keys is an anti-pattern when the list order can change, as it leads to subtle rendering bugs.

---

## 3. Props

### What are Props?
Props (short for "properties") are read-only inputs passed from a parent component to a child component. They enable one-way data flow downward through the component tree. A child component must never modify its own props.

```jsx
function Button({ label, onClick, disabled = false }) {
  return (
    <button onClick={onClick} disabled={disabled}>
      {label}
    </button>
  );
}

// Usage
<Button label="Submit" onClick={handleSubmit} />
```

### Prop Drilling
Passing props through multiple intermediate components that do not need them is called "prop drilling". It makes code harder to maintain. Solutions include the Context API, state management libraries (Redux, Zustand), or component composition.

### children Prop
The `children` prop is a special prop that contains whatever is placed between a component's opening and closing tags.

```jsx
function Card({ children, title }) {
  return (
    <div className="card">
      <h2>{title}</h2>
      {children}
    </div>
  );
}

// Usage
<Card title="My Card">
  <p>This is the content inside the card.</p>
</Card>
```

### Default Props and PropTypes
Default values can be set for props directly in the function signature using destructuring. `PropTypes` (from the `prop-types` package) allow runtime type checking of props during development.

---

## 4. State

### What is State?
State is an object managed internally by a component that can change over time. Unlike props, state is fully private and controlled by the component itself. When state is updated, React schedules a re-render of that component and its children.

### useState Hook
`useState` is the primary hook for adding state to a functional component.

```jsx
const [count, setCount] = useState(0);
// count: current state value
// setCount: setter function to update state
// 0: initial value
```

### State Update Rules
1. **Immutability**: Never mutate state directly. Always create a new value.
2. **Functional Updates**: When the new state depends on the previous state, use a functional form of the setter to avoid stale closures.
   ```jsx
   setCount(prevCount => prevCount + 1); // Correct
   setCount(count + 1); // Can be buggy in async contexts
   ```
3. **Batching**: React batches multiple `setState` calls within a single event handler into a single re-render for performance. In React 18, automatic batching also works inside Promises and timeouts.

### State vs Props
| Feature   | Props        | State        |
|-----------|--------------|--------------|
| Mutability | Immutable   | Mutable (via setter) |
| Ownership  | Parent sets | Component itself |
| Purpose    | Configure component | Track changes over time |

---

## 5. Hooks

### What are Hooks?
React Hooks are special functions that let you "hook into" React features (state, lifecycle, context, etc.) from functional components. They were introduced in React 16.8 to replace class component lifecycle methods.

### Rules of Hooks (Critical)
1. **Only Call Hooks at the Top Level**: Do not call Hooks inside loops, conditions, or nested functions. This ensures Hooks are called in the same order on every render, which is how React tracks state between calls.
2. **Only Call Hooks from React Functions**: Call Hooks from React function components or from custom Hooks. Do not call them from regular JavaScript functions.

### Core Built-in Hooks
- `useState`: Adds state to a component.
- `useEffect`: Performs side effects (data fetching, subscriptions, DOM manipulation).
- `useContext`: Reads and subscribes to context.
- `useRef`: Creates a mutable reference that persists across renders.
- `useReducer`: Alternative to `useState` for complex state logic.
- `useMemo`: Memoizes an expensive computed value.
- `useCallback`: Memoizes a function reference.
- `useLayoutEffect`: Like `useEffect`, but fires synchronously after all DOM mutations.
- `useId`: Generates a unique ID, useful for accessibility attributes.
- `useTransition`: Marks state updates as non-urgent, keeping the UI responsive.

---

## 6. useEffect

### What is useEffect?
`useEffect` lets you synchronize a component with an external system (server, browser API, 3rd party library). It is the mechanism for performing side effects in functional components.

```jsx
useEffect(() => {
  // Effect code runs here
  // e.g., fetch data, subscribe to an event, update document.title

  return () => {
    // Cleanup function runs here
    // Runs before: component unmounts OR before the effect re-runs
  };
}, [dependency1, dependency2]); // Dependency array
```

### Dependency Array Behavior
| Dependency Array | Effect Runs |
|------------------|-------------|
| Not provided     | After every single render |
| `[]` (empty)     | Only once after the initial mount |
| `[a, b]`         | After initial mount AND whenever `a` or `b` changes |

### The Cleanup Function
The function returned from `useEffect` is the cleanup function. It is essential for preventing memory leaks and stale subscriptions.

Common cleanup scenarios:
- **Event listeners**: `window.removeEventListener(...)`
- **Timers**: `clearInterval(intervalId)` or `clearTimeout(timeoutId)`
- **Subscriptions**: Unsubscribing from WebSockets or observables
- **AbortController**: Cancelling in-progress `fetch` requests

```jsx
useEffect(() => {
  const controller = new AbortController();

  fetch('/api/data', { signal: controller.signal })
    .then(res => res.json())
    .then(setData);

  return () => controller.abort(); // Cancel fetch on unmount
}, []);
```

### Common useEffect Mistakes
1. **Forgetting cleanup**: Leads to memory leaks, stale event listeners, or stale closures.
2. **Missing dependencies**: If a variable used inside the effect is not in the dependency array, the effect captures a stale value (stale closure bug).
3. **Infinite loops**: Setting state inside `useEffect` without a dependency array causes an infinite loop (state update → re-render → effect runs → state update...).
4. **Race conditions in data fetching**: Multiple rapid renders can trigger multiple fetches; only the last one should update state. Solved with cleanup via `AbortController`.

---

## 7. useMemo

### What is useMemo?
`useMemo` is a React Hook that caches (memoizes) the result of a calculation between re-renders. It only recomputes the value when one of the specified dependencies has changed.

```jsx
const sortedList = useMemo(() => {
  // This expensive sort only runs when 'list' or 'criteria' changes
  return expensiveSort(list, criteria);
}, [list, criteria]);
```

### When to Use useMemo
- **Expensive computations**: Filtering, sorting, or transforming large arrays.
- **Referential equality**: Creating objects or arrays that are passed as props to memoized child components (`React.memo`), because objects created inline are new references on every render.

### When NOT to Use useMemo
- **Cheap computations**: Do not memoize simple operations (string concatenation, basic arithmetic). The overhead of memoization itself can be more costly.
- **Premature optimization**: First, profile to find bottlenecks. `useMemo` adds code complexity.

---

## 8. useCallback

### What is useCallback?
`useCallback` is a React Hook that caches a function definition between re-renders. It only returns a new function reference when one of its dependencies changes.

```jsx
const handleClick = useCallback(() => {
  doSomething(id);
}, [id]); // Only a new function if 'id' changes
```

### Why is this needed?
In JavaScript, every time a function is defined (e.g., inside a component body), it creates a new function object in memory. Even if the logic is identical, `oldFn === newFn` is `false`. This breaks memoization.

When you pass a function as a prop to a `React.memo`-wrapped child:
- Without `useCallback`: The child re-renders on every parent render because it receives a new function reference every time.
- With `useCallback`: The child only re-renders when the function's dependencies change.

### useMemo vs useCallback
- `useMemo` memoizes a **computed value** (the result of calling a function).
- `useCallback` memoizes a **function itself** (the function definition).
- `useCallback(fn, deps)` is equivalent to `useMemo(() => fn, deps)`.

---

## 9. Context API

### What is the Context API?
The Context API is React's built-in mechanism for sharing values across the component tree without passing props at every level. It solves the "prop drilling" problem.

### How to Use Context (3 Steps)

**Step 1: Create the Context**
```jsx
const ThemeContext = React.createContext('light'); // 'light' is the default value
```

**Step 2: Provide the Context**
Wrap the part of the component tree that needs access to the context with the Provider. The `value` prop is what gets shared.
```jsx
function App() {
  const [theme, setTheme] = useState('dark');
  return (
    <ThemeContext.Provider value={{ theme, setTheme }}>
      <MainLayout />
    </ThemeContext.Provider>
  );
}
```

**Step 3: Consume the Context**
Any descendant component can access the context value using the `useContext` hook.
```jsx
function Button() {
  const { theme, setTheme } = useContext(ThemeContext);
  return (
    <button className={theme} onClick={() => setTheme('light')}>
      Toggle Theme
    </button>
  );
}
```

### Performance Consideration
All consumers of a Context re-render whenever the Provider's `value` changes. If the `value` is an object created inline (e.g., `value={{ user, setUser }}`), it creates a new object reference on every parent render, causing all consumers to re-render. Solution: memoize the value with `useMemo`.

### Context vs Redux
Context API is suitable for low-frequency updates (theme, locale, authentication). For complex state with frequent updates (shopping cart, real-time data), a dedicated state management solution like Redux Toolkit or Zustand is more performant.

---

## 10. Virtual DOM

### What is the Virtual DOM?
The Virtual DOM (VDOM) is a lightweight, in-memory JavaScript representation of the real browser DOM. It is a plain JavaScript object tree that mirrors the structure of the actual DOM.

### How it Works
1. When state or props change, React creates a new Virtual DOM tree representing the updated UI.
2. React compares the new VDOM tree with the previous one (this process is called **Diffing**).
3. React calculates the minimum set of changes needed to bring the real DOM in sync with the new VDOM.
4. React applies only those changes to the actual browser DOM (this is called **Patching** or **Committing**).

### Why is it Faster?
Direct DOM manipulations are slow because every DOM operation can trigger reflows and repaints in the browser. By batching changes and applying a minimal set of updates, React minimizes expensive browser layout recalculations.

---

## 11. Reconciliation

### What is Reconciliation?
Reconciliation is the algorithm React uses to diff two Virtual DOM trees (the old and the new) and figure out what changed. React uses a heuristic O(n) algorithm instead of the theoretically optimal O(n³) algorithm for tree diffing.

### Two Key Heuristics
1. **Different Types, Different Trees**: If the root element of a subtree changes type (e.g., `<div>` becomes `<span>`), React tears down the old tree entirely and builds the new one from scratch. All child components within are also unmounted and remounted.

2. **Keys for Lists**: When rendering lists of child elements, React uses the `key` prop to match children across renders. If a child's key matches a key in the new tree, React reuses the existing DOM element and updates its attributes. If a key is new, the element is created. If a key is missing in the new tree, the element is destroyed.

### Why Keys Matter
Without keys, React uses positional index by default. This is problematic when items are added to the beginning of a list or when the list is reordered — React will incorrectly update existing elements instead of creating new ones, leading to state bugs in controlled components.

---

## 12. React Fiber

### What is React Fiber?
React Fiber is the complete rewrite of React's core reconciliation engine, introduced in React 16. It is the internal architecture that enables React's advanced scheduling capabilities.

### Problems Fiber Solves
The old Stack Reconciler worked synchronously — once a reconciliation pass started, it couldn't be interrupted until the entire tree was processed. For large component trees, this could block the main thread for milliseconds, making the UI feel janky (dropping animation frames, delayed input responses).

### How Fiber Works
Fiber breaks down rendering work into small units called **fiber nodes** (one per component). These units of work can be:
- **Paused** and resumed later.
- **Aborted** if a higher-priority update comes in.
- **Reused** if the work is still valid.

React uses a **priority-based scheduling** model:
- **Urgent updates** (user input, clicks): processed synchronously.
- **Non-urgent updates** (background data fetching results): can be deferred.

### Fiber Enables
- **Concurrent Mode**: React can work on multiple versions of the UI simultaneously.
- **Suspense**: Components can "wait" for async operations (data fetching, lazy loading) before rendering.
- **useTransition / useDeferredValue**: Marks state updates as non-urgent, keeping the UI responsive.
- **Streaming Server-Side Rendering**: Sends HTML to the client in chunks as it's generated.

---

## 13. Performance Optimization

### React.memo
`React.memo` is a Higher-Order Component (HOC) that memoizes a functional component. It performs a shallow comparison of the component's props. If the props have not changed, the component will not re-render.

```jsx
const MemoizedChild = React.memo(function Child({ name, onClick }) {
  // Only re-renders if 'name' or 'onClick' change (by reference)
  return <button onClick={onClick}>{name}</button>;
});
```

### Key Performance Strategies
1. **Memoization**: Use `React.memo`, `useMemo`, `useCallback` to prevent unnecessary re-renders.
2. **Code Splitting**: Use `React.lazy` and `Suspense` to load components only when they are needed, reducing the initial bundle size.
   ```jsx
   const LazyPage = React.lazy(() => import('./LazyPage'));
   ```
3. **Windowing / Virtualization**: For long lists (1000+ items), only render the items visible in the viewport using libraries like `react-window` or `react-virtual`.
4. **Avoid Anonymous Functions in JSX**: `<Button onClick={() => doThing(id)} />` creates a new function on every render. Use `useCallback` if the child is memoized.
5. **Key prop on lists**: Always provide stable, unique keys for list items.
6. **Lazy Initial State**: If initial state requires an expensive computation, pass a function to `useState`: `useState(() => computeExpensiveInitialState())`.
7. **Profiler**: Use the React DevTools Profiler tab to measure render times and identify bottlenecks before optimizing.

---

## 14. React Router

### What is React Router?
React Router (v6+) is the standard library for client-side routing in React applications. It enables navigation between different views without a full page reload.

### Core Components (v6)
- `<BrowserRouter>`: Wraps the app and uses the HTML5 History API.
- `<Routes>`: A container that renders only the first matching `<Route>`.
- `<Route path="/about" element={<About />} />`: Defines a path and the component to render.
- `<Link to="/about">`: Renders an `<a>` tag that navigates without a reload.
- `<NavLink>`: Like `<Link>` but adds an `active` CSS class when the route matches.
- `<Navigate to="/login" />`: Programmatically redirects.
- `<Outlet>`: Renders nested child routes within a parent layout route.

### Hooks (v6)
- `useParams()`: Returns URL parameters (e.g., `/users/:id` → `{ id: '123' }`).
- `useNavigate()`: Returns a function for programmatic navigation.
- `useLocation()`: Returns the current `location` object (pathname, search, hash, state).
- `useSearchParams()`: Read and update URL query parameters.

### Nested Routes and Layouts
React Router v6 supports layout routes. A parent route renders a shared layout, and an `<Outlet>` component renders the active child route.

```jsx
<Routes>
  <Route path="/" element={<Layout />}>  {/* Layout rendered always */}
    <Route index element={<Home />} />   {/* Renders at "/" */}
    <Route path="about" element={<About />} /> {/* Renders at "/about" */}
  </Route>
</Routes>
```

---

## 15. Lifecycle Concepts

### Component Lifecycle Phases
Every React component goes through three main phases:

**1. Mounting** (component is created and inserted into the DOM)
- Function component body runs (renders JSX).
- `useEffect(() => { ... }, [])` runs after the first paint.
- Class: `constructor()` → `render()` → `componentDidMount()`.

**2. Updating** (props or state change, causing a re-render)
- Component function re-runs, producing a new Virtual DOM.
- React diffs and patches the real DOM.
- `useEffect(() => { ... }, [dep])` re-runs if `dep` changed.
- Cleanup of the previous effect runs first.
- Class: `shouldComponentUpdate()` → `render()` → `componentDidUpdate()`.

**3. Unmounting** (component is removed from the DOM)
- The cleanup function returned from `useEffect` runs.
- Class: `componentWillUnmount()`.

### Lifecycle Method to Hook Mapping
| Class Lifecycle Method     | Hooks Equivalent |
|----------------------------|------------------|
| `componentDidMount`        | `useEffect(() => {...}, [])` |
| `componentDidUpdate`       | `useEffect(() => {...}, [deps])` |
| `componentWillUnmount`     | Return cleanup from `useEffect` |
| `shouldComponentUpdate`    | `React.memo` / `useMemo` |
| `getDerivedStateFromProps` | Calculated state in render body |

---

## 16. Custom Hooks

### What is a Custom Hook?
A Custom Hook is a JavaScript function whose name starts with `use` and that calls other React Hooks. Custom Hooks allow you to extract reusable stateful logic from components without changing the component hierarchy.

```jsx
// Custom Hook: useWindowSize
function useWindowSize() {
  const [size, setSize] = useState({
    width: window.innerWidth,
    height: window.innerHeight,
  });

  useEffect(() => {
    const handleResize = () => setSize({
      width: window.innerWidth,
      height: window.innerHeight,
    });
    window.addEventListener('resize', handleResize);
    return () => window.removeEventListener('resize', handleResize);
  }, []);

  return size;
}

// Usage in any component
function Component() {
  const { width, height } = useWindowSize();
  return <p>Window: {width} x {height}</p>;
}
```

### Benefits
- Eliminates code duplication.
- Keeps components clean and focused on UI.
- Fully testable in isolation.

---

## 17. useRef

### What is useRef?
`useRef` returns a mutable ref object whose `.current` property is initialized to the passed argument. The ref object persists for the full lifetime of the component, and mutating `.current` does NOT trigger a re-render.

### Two Primary Use Cases

**1. Accessing DOM Elements Directly**
```jsx
const inputRef = useRef(null);

function focusInput() {
  inputRef.current.focus(); // Direct DOM access
}

return <input ref={inputRef} />;
```

**2. Storing Mutable Values Without Re-render**
```jsx
const timerRef = useRef(null);

function startTimer() {
  timerRef.current = setInterval(() => console.log('tick'), 1000);
}

function stopTimer() {
  clearInterval(timerRef.current); // Access timer ID without re-render
}
```

---

## 18. useReducer

### What is useReducer?
`useReducer` is an alternative to `useState` for managing complex state logic. It is inspired by the Redux pattern. It accepts a reducer function and an initial state, and returns the current state and a dispatch function.

```jsx
function reducer(state, action) {
  switch (action.type) {
    case 'increment': return { count: state.count + 1 };
    case 'decrement': return { count: state.count - 1 };
    case 'reset': return { count: 0 };
    default: throw new Error('Unknown action: ' + action.type);
  }
}

const [state, dispatch] = useReducer(reducer, { count: 0 });

// Usage
<button onClick={() => dispatch({ type: 'increment' })}>+</button>
```

### When to Use useReducer
- When next state depends on previous state in complex ways.
- When you have multiple sub-values in state that are updated together.
- When the state update logic is complex and you want to extract it for testing.

---

## 19. Error Boundaries

### What is an Error Boundary?
An Error Boundary is a React class component that catches JavaScript errors anywhere in its child component tree, logs them, and displays a fallback UI instead of a crashed component tree. They must be class components (no Hook equivalent yet).

```jsx
class ErrorBoundary extends React.Component {
  state = { hasError: false };

  static getDerivedStateFromError(error) {
    return { hasError: true };
  }

  componentDidCatch(error, errorInfo) {
    logErrorToService(error, errorInfo); // Log to Sentry, etc.
  }

  render() {
    if (this.state.hasError) {
      return <h2>Something went wrong.</h2>;
    }
    return this.props.children;
  }
}

// Usage
<ErrorBoundary>
  <MyComponent />
</ErrorBoundary>
```

---

## 20. React Suspense and Lazy Loading

### React.lazy
`React.lazy` enables dynamic import of a component. The component is only loaded when it is first rendered.

```jsx
const LazyChart = React.lazy(() => import('./Chart'));
```

### Suspense
`Suspense` wraps lazy-loaded components and shows a fallback UI while waiting for them to load.

```jsx
<Suspense fallback={<Spinner />}>
  <LazyChart />
</Suspense>
```

### Data Fetching with Suspense (React 18+)
With libraries like React Query or the `use` API, `Suspense` can also handle asynchronous data fetching. A component "suspends" (throws a Promise) while data is loading, and the nearest `Suspense` boundary shows the fallback.

---

## 21. Common Interview Questions & Answers

**Q: What is the difference between state and props?**
A: Props are read-only inputs passed from parent to child for configuration. State is mutable data owned by the component itself, used to track things that change over time. Changing state triggers a re-render; mutating props is not allowed.

**Q: Why do we need keys in lists?**
A: Keys give React a stable identity for each element in a list. During reconciliation, React uses keys to match elements between renders. Without keys, React may incorrectly reuse DOM nodes, causing state corruption in items. Keys should be stable, unique IDs—not array indices when the order can change.

**Q: What is the difference between useEffect and useLayoutEffect?**
A: Both run after render, but at different times. `useEffect` runs asynchronously after the browser has painted. `useLayoutEffect` runs synchronously after all DOM mutations but before the browser paints. Use `useLayoutEffect` when you need to read layout from the DOM and synchronously re-render to avoid a flicker (e.g., measuring element size).

**Q: How do you prevent a child component from re-rendering?**
A: Wrap the component in `React.memo`. Ensure that any props passed to it are stable references. Use `useCallback` for function props and `useMemo` for object/array props.

**Q: What is the Fiber architecture?**
A: Fiber is React's internal reconciliation engine introduced in React 16. It breaks rendering work into small fiber units that can be paused, aborted, and resumed. This enables concurrent features like Suspense, useTransition, and streaming SSR, keeping the UI responsive even during heavy rendering work.

**Q: What is prop drilling and how do you solve it?**
A: Prop drilling is when a prop must be passed through multiple intermediate components that don't need it, just to reach a deeply nested child. Solutions: Context API (for global/shared state), state management libraries (Redux, Zustand), or component composition.

**Q: What is the Dependency Array in useEffect?**
A: It is the second argument to `useEffect`. It controls when the effect re-runs. An empty array `[]` means the effect runs only once on mount. An array with values `[a, b]` means the effect runs whenever `a` or `b` changes. Omitting it means the effect runs after every render.

**Q: Explain the cleanup function in useEffect.**
A: The function returned from `useEffect` is the cleanup. It runs before the component unmounts and before the effect re-runs on subsequent renders. It is used to cancel subscriptions, clear timers, and abort fetch requests to prevent memory leaks and stale updates.

**Q: What is the difference between useMemo and useCallback?**
A: `useMemo` memoizes the *result* of a calculation (a value). `useCallback` memoizes a *function definition* (a reference). Both prevent unnecessary work on re-renders. Use `useMemo` for expensive derived values and `useCallback` for functions passed as props to memoized children.

**Q: How does Context API work and what are its limitations?**
A: Context provides a way to share values through the component tree without prop drilling. A `Provider` wraps the tree and passes a `value`. Any descendant using `useContext` subscribes to that value. Limitation: All consumers re-render when the Provider's `value` changes, which can cause performance issues with frequent updates if not properly memoized.
