# System Design Technical Documentation & Interview Knowledge Base

Source: "Designing Data-Intensive Applications" (Martin Kleppmann), High Scalability Blog, Curated Technical Notes
Topic: System Design
Difficulty: Intermediate to Advanced

---

## 1. System Design Process

When asked a system design question, follow this structured approach:
1. **Clarify requirements**: Functional (what it does) vs Non-functional (how well it does it — scalability, availability, latency).
2. **Estimate scale**: DAU, requests/second, storage, bandwidth.
3. **Define the API**: Key endpoints and data formats.
4. **Design the data model**: Schema, storage choices.
5. **High-level architecture**: Draw core components and their interactions.
6. **Deep dive**: Discuss bottlenecks, trade-offs, and specific components.

---

## 2. Scalability

### Vertical Scaling (Scale Up)
Adding more resources (CPU, RAM, faster disks) to a single machine. Simple but has a hardware limit and creates a single point of failure.

### Horizontal Scaling (Scale Out)
Adding more machines and distributing the load across them. More complex but theoretically limitless. Requires a load balancer.

### Load Balancing
A load balancer distributes incoming requests across multiple servers. Algorithms:
- **Round Robin**: Requests distributed sequentially.
- **Least Connections**: Sent to the server with fewest active connections.
- **IP Hash**: Client IP determines which server handles the request (sticky sessions).

---

## 3. Caching

Caching stores frequently accessed data in a fast-access layer (RAM) to reduce load on databases and improve response times.

### Cache Invalidation Strategies
- **Write-Through**: Data is written to cache and database simultaneously. Cache is always consistent. Slower writes.
- **Write-Behind (Write-Back)**: Data is written to cache first; DB is updated asynchronously. Faster writes. Risk of data loss.
- **Cache-Aside (Lazy Loading)**: Application checks cache first. On miss, reads from DB, then updates cache. Most common pattern.
- **Read-Through**: Cache handles the DB read on a miss automatically.

### Cache Eviction Policies
- **LRU (Least Recently Used)**: Evicts the least recently accessed item. Most common.
- **LFU (Least Frequently Used)**: Evicts the item used least often.
- **FIFO (First In, First Out)**: Evicts the oldest item.
- **TTL (Time To Live)**: Items expire automatically after a set time.

### Redis
Redis is an in-memory data store used for caching, session management, pub/sub messaging, and distributed locks.
- Supports Strings, Lists, Sets, Sorted Sets, Hashes, and more.
- Persistence options: RDB (snapshots) and AOF (Append-Only File).
- Master-Replica replication for read scaling and fault tolerance.
- Cluster mode for horizontal scaling.

---

## 4. Databases

### SQL (Relational) Databases
- **ACID transactions**: Atomicity, Consistency, Isolation, Durability.
- Best for: complex relationships, financial systems, data requiring strict consistency.
- Examples: PostgreSQL, MySQL.
- **Normalization**: Reduce data redundancy by organizing data into related tables.
- **Sharding**: Partition data horizontally across multiple DB servers.

### NoSQL Databases
Designed for specific use cases that don't fit the relational model.
- **Document Stores** (MongoDB): Flexible JSON documents. Good for content management, catalogues.
- **Key-Value Stores** (Redis, DynamoDB): Ultra-fast for simple lookups by key.
- **Column-Family Stores** (Cassandra, HBase): Optimized for writes and time-series data. Highly available.
- **Graph Databases** (Neo4j): Model relationships as first-class citizens. Best for social networks, recommendation engines.

### CAP Theorem
A distributed data store can guarantee only 2 of 3 properties simultaneously:
- **C**onsistency: All nodes see the same data at the same time.
- **A**vailability: Every request receives a response.
- **P**artition Tolerance: System continues operating even if network partitions occur.

Since network partitions are inevitable in distributed systems, the real choice is between **CP** (consistent but may be unavailable during partition) and **AP** (available but may return stale data during partition).

---

## 5. APIs

### REST (Representational State Transfer)
Uses HTTP methods (GET, POST, PUT, PATCH, DELETE). Stateless. Resources identified by URLs. Response in JSON. Simple and widely adopted.

### GraphQL
Client specifies exactly what data it needs in a query. Single endpoint. Reduces over-fetching and under-fetching. Good for complex, nested data with diverse clients.

### gRPC
Uses Protocol Buffers (binary format) over HTTP/2. Extremely fast. Strong typing via `.proto` files. Ideal for internal microservice communication.

### WebSockets
Full-duplex, persistent connection between client and server. Enables real-time, bidirectional communication. Used for: chat applications, live notifications, collaborative editing, real-time dashboards.

---

## 6. Message Queues

Message queues decouple producers from consumers. A producer sends a message to the queue; a consumer processes it asynchronously. This improves reliability, scalability, and handles traffic spikes.

### Use Cases
- Send email/SMS after user signup (async, non-blocking).
- Process uploaded images/videos in the background.
- Distribute work across multiple worker instances.

### Key Systems
- **RabbitMQ**: Traditional message broker. Supports complex routing, acknowledgments.
- **Apache Kafka**: Distributed log. Optimized for high-throughput event streaming. Messages are retained and can be replayed. Used for analytics pipelines, event sourcing.
- **Redis Pub/Sub / BullMQ**: Simpler queue for Node.js applications.

---

## 7. Content Delivery Networks (CDN)

A CDN is a geographically distributed network of servers that caches static content (images, videos, JS, CSS) close to users. This reduces latency and offloads origin server traffic.

- Users are served from the nearest CDN edge node (Point of Presence / PoP).
- Cache hits serve content without hitting the origin server.
- Examples: Cloudflare, AWS CloudFront, Akamai.

---

## 8. Microservices vs Monolith

### Monolithic Architecture
All components of the application are deployed as a single unit. Simple to develop and deploy initially. As it grows, it becomes harder to scale, maintain, and deploy independently.

### Microservices Architecture
Application is split into small, independently deployable services, each responsible for a specific business capability. Services communicate via APIs (REST, gRPC) or message queues.

**Benefits**: Independent scaling, independent deployment, technology heterogeneity, fault isolation.
**Challenges**: Network latency, distributed system complexity, data consistency, service discovery.

### Service Discovery
When microservices are deployed dynamically (e.g., Kubernetes), they need a way to find each other's network locations. Tools: Kubernetes DNS, Consul, Eureka.

---

## 9. Rate Limiting

Prevents abuse and ensures fair usage by limiting the number of requests a client can make in a given time window.

### Algorithms
- **Token Bucket**: A bucket holds tokens. Each request consumes a token. Tokens are refilled at a fixed rate. Allows bursts.
- **Leaky Bucket**: Requests are added to a queue (bucket) and processed at a fixed rate. Smooths out bursts.
- **Fixed Window Counter**: Count requests per fixed time window (e.g., 100 req/minute). Simple but allows burst at window boundary.
- **Sliding Window Log**: Track timestamps of all requests. Accurate but memory-intensive.
- **Sliding Window Counter**: Hybrid of fixed window and sliding window log. Good balance of accuracy and efficiency.

---

## 10. Consistency Patterns

### Strong Consistency
After a write, all reads return the new value. Easiest to reason about but highest latency. (e.g., SQL databases, CP systems).

### Eventual Consistency
After a write, reads *eventually* return the new value. Low latency, high availability. Requires handling stale reads. (e.g., DNS, Cassandra, DynamoDB).

### Read-Your-Writes Consistency
After a write by user X, user X always reads their own write. Other users may see stale data. Common in social media (you see your own post immediately).

---

## 11. Common Design Problems

### Design a URL Shortener (e.g., bit.ly)
- **API**: `POST /shorten` (returns short code), `GET /{code}` (redirects).
- **Key Generation**: Use a base62 encoding of an auto-incrementing ID, or generate a random 7-char string and check for collisions.
- **Storage**: Key-Value store (Redis for hot URLs, MySQL/Cassandra for persistence).
- **Redirection**: HTTP 301 (permanent, browser caches) vs 302 (temporary, every request hits server — preferred for analytics).
- **Scale**: CDN for popular URLs, read replicas, caching.

### Design a Chat Application
- **Real-time**: WebSockets for persistent connection.
- **Message storage**: Database (Cassandra for time-series messages).
- **Presence**: Heartbeat mechanism + Redis for online status.
- **Message delivery**: At-least-once delivery. Clients acknowledge receipt.

### Design a News Feed (e.g., Twitter/Instagram)
- **Push model (Fan-out on write)**: When a user posts, push to all followers' feeds. Fast reads, slow writes. Bad for users with millions of followers.
- **Pull model (Fan-out on read)**: Merge feeds of everyone a user follows at read time. Slow reads, fast writes.
- **Hybrid**: Use push for regular users, pull for celebrities.

---

## 12. Common Interview Questions

**Q: How would you design a system to handle 10 million users?**
A: Use horizontal scaling with a load balancer. Add a CDN for static assets. Use caching (Redis) for frequent DB queries. Use a read replica database. Partition the database if needed. Use async message queues for heavy processing. Consider microservices to scale individual bottlenecks independently.

**Q: What is the CAP theorem?**
A: A distributed system can guarantee only two of three: Consistency (all nodes see the same data), Availability (all requests get a response), and Partition Tolerance (system works despite network failures). Since network partitions always happen, you choose between Consistency (CP) or Availability (AP).

**Q: What is the difference between SQL and NoSQL?**
A: SQL databases have a fixed schema, support ACID transactions and complex JOINs, and scale vertically. NoSQL databases have flexible schemas, scale horizontally, and are optimized for specific use cases (documents, key-value, wide-column, graph). Choose based on data structure, consistency requirements, and scale needs.

**Q: How does a CDN work?**
A: A CDN caches static content at geographically distributed edge servers. When a user requests content, it is served from the nearest edge node (PoP) rather than the origin server. This reduces latency and origin server load. If the edge node doesn't have the content (cache miss), it fetches it from origin, caches it, then serves it.

**Q: What is eventual consistency?**
A: In eventual consistency, after a write, different nodes may temporarily return stale data. However, given enough time with no new updates, all nodes will converge to the same value. It allows for high availability and low latency at the cost of momentarily stale reads.
