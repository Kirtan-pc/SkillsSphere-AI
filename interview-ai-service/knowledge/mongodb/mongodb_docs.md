# MongoDB Technical Documentation & Interview Knowledge Base

Source: Official MongoDB Documentation (mongodb.com), Curated Technical Notes
Topic: MongoDB
Difficulty: Beginner to Advanced

---

## 1. What is MongoDB?

MongoDB is a document-oriented NoSQL database. Instead of storing data in rows and columns (like relational databases), MongoDB stores data as **BSON** (Binary JSON) documents inside **collections**. Each document is a flexible, schema-less JSON-like object.

### Key Concepts
- **Database**: A container for collections. Equivalent to a SQL database.
- **Collection**: A group of documents. Equivalent to a SQL table.
- **Document**: A single record in a collection. Equivalent to a SQL row, but stored as JSON-like BSON.
- **Field**: A key-value pair in a document. Equivalent to a SQL column.
- **_id**: Every document has a unique `_id` field (default is `ObjectId`).

### NoSQL vs SQL Comparison
| Concept | SQL (Relational) | MongoDB (NoSQL) |
|---------|-------------------|-----------------|
| Structure | Tables, rows, columns | Collections, documents, fields |
| Schema | Rigid, predefined | Flexible, dynamic |
| Joins | JOIN queries | `$lookup` aggregation, embedding |
| Scaling | Vertical (scale up) | Horizontal (scale out / sharding) |
| Transactions | ACID by default | ACID multi-doc from v4.0+ |

---

## 2. CRUD Operations

### Create
```js
// Insert one document
db.users.insertOne({ name: "Alice", age: 30, email: "alice@example.com" });

// Insert many documents
db.users.insertMany([
  { name: "Bob", age: 25 },
  { name: "Charlie", age: 35 },
]);
```

### Read
```js
// Find all documents
db.users.find({});

// Find with filter
db.users.find({ age: { $gte: 25 } });

// Find one document
db.users.findOne({ email: "alice@example.com" });

// Projection (select specific fields)
db.users.find({}, { name: 1, email: 1, _id: 0 });

// Sort, limit, skip
db.users.find({}).sort({ age: -1 }).limit(10).skip(20);
```

### Update
```js
// Update one document
db.users.updateOne(
  { name: "Alice" },              // Filter
  { $set: { age: 31 } }          // Update operator
);

// Update many
db.users.updateMany(
  { age: { $lt: 18 } },
  { $set: { isMinor: true } }
);

// Upsert: insert if not found
db.users.updateOne(
  { email: "new@example.com" },
  { $set: { name: "New User" } },
  { upsert: true }
);
```

### Delete
```js
db.users.deleteOne({ name: "Bob" });
db.users.deleteMany({ age: { $lt: 18 } });
```

---

## 3. Query Operators

### Comparison Operators
| Operator | Meaning |
|----------|---------|
| `$eq` | Equal |
| `$ne` | Not equal |
| `$gt` | Greater than |
| `$gte` | Greater than or equal |
| `$lt` | Less than |
| `$lte` | Less than or equal |
| `$in` | Matches any value in array |
| `$nin` | Does not match any value in array |

### Logical Operators
```js
// AND (all conditions must match)
db.users.find({ $and: [{ age: { $gte: 18 } }, { age: { $lte: 60 } }] });

// OR (at least one condition must match)
db.users.find({ $or: [{ city: "New York" }, { city: "London" }] });

// NOT
db.users.find({ age: { $not: { $gt: 30 } } });
```

### Array Operators
```js
// $elemMatch: at least one element matches all criteria
db.products.find({ ratings: { $elemMatch: { score: { $gt: 4 }, reviewer: "Alice" } } });

// $all: array contains ALL specified elements
db.products.find({ tags: { $all: ["electronics", "sale"] } });

// $size: array has exact number of elements
db.products.find({ tags: { $size: 3 } });
```

---

## 4. Aggregation Framework

The Aggregation Framework is MongoDB's most powerful feature. It processes data records through a pipeline of stages.

### Common Pipeline Stages
```js
db.orders.aggregate([
  // Stage 1: Filter documents
  { $match: { status: "completed", total: { $gte: 100 } } },

  // Stage 2: Group and compute
  { $group: {
    _id: "$customerId",
    totalRevenue: { $sum: "$total" },
    orderCount: { $sum: 1 },
    avgOrder: { $avg: "$total" }
  }},

  // Stage 3: Sort by total revenue descending
  { $sort: { totalRevenue: -1 } },

  // Stage 4: Limit results
  { $limit: 10 },

  // Stage 5: Join with another collection
  { $lookup: {
    from: "customers",       // Collection to join
    localField: "_id",       // Field from current collection
    foreignField: "_id",     // Field from "customers" collection
    as: "customerDetails"    // Output array field name
  }},

  // Stage 6: Unwind the joined array
  { $unwind: "$customerDetails" },

  // Stage 7: Project (shape) the output
  { $project: {
    customerName: "$customerDetails.name",
    totalRevenue: 1,
    orderCount: 1,
    _id: 0
  }}
]);
```

### Accumulator Operators (used in $group)
- `$sum`: Total sum.
- `$avg`: Average.
- `$min` / `$max`: Minimum / Maximum value.
- `$push`: Adds values to an array.
- `$addToSet`: Adds unique values to an array.
- `$count`: Counts documents.
- `$first` / `$last`: First / Last value in group.

---

## 5. Indexing

An index is a special data structure that stores a small portion of the collection's data in an easy-to-traverse form. Without an index, MongoDB must perform a **Collection Scan** (scan every document). With an index, it performs a fast **Index Scan**.

### Creating Indexes
```js
// Single field index
db.users.createIndex({ email: 1 }); // 1 = ascending, -1 = descending

// Compound index
db.orders.createIndex({ customerId: 1, createdAt: -1 });

// Unique index (enforces uniqueness)
db.users.createIndex({ email: 1 }, { unique: true });

// Sparse index (only indexes documents with the field)
db.users.createIndex({ phone: 1 }, { sparse: true });

// TTL index (auto-delete documents after a time period)
db.sessions.createIndex({ createdAt: 1 }, { expireAfterSeconds: 3600 });

// Text index (full-text search)
db.articles.createIndex({ title: "text", content: "text" });
```

### Explain Plans
Use `.explain('executionStats')` to analyze query performance.
```js
db.users.find({ email: "alice@example.com" }).explain('executionStats');
// Look for 'IXSCAN' (index scan) vs 'COLLSCAN' (collection scan — bad for large collections)
```

### Index Best Practices
1. Create indexes on fields used in `$match`, `$sort`, `$lookup`.
2. Compound index field order matters: most selective field first, then sort fields.
3. The **ESR Rule**: Equality fields first, Sort fields second, Range fields last.
4. Indexes have a write overhead — don't index every field.
5. Use `db.collection.getIndexes()` to audit existing indexes.

---

## 6. Schema Design

### Embedding vs Referencing
**Embedding** (denormalization): Store related data in the same document.
- Best for: one-to-one, one-to-few relationships. Data that is always read together.
- Pros: Fast reads (single query). No joins needed.
- Cons: Document size limit is 16MB. Data duplication.

**Referencing** (normalization): Store a reference (ObjectId) to a document in another collection.
- Best for: one-to-many, many-to-many relationships. Data that is read independently.
- Pros: No duplication. No size limit concerns.
- Cons: Requires multiple queries or `$lookup`.

```js
// Embedding (Post with comments embedded)
{
  _id: ObjectId("..."),
  title: "My Post",
  comments: [
    { author: "Alice", text: "Great post!", date: ISODate("...") },
    { author: "Bob", text: "Thanks!", date: ISODate("...") }
  ]
}

// Referencing (Post references User)
{
  _id: ObjectId("..."),
  title: "My Post",
  authorId: ObjectId("user_id_here") // Reference to users collection
}
```

---

## 7. Transactions

MongoDB supports ACID multi-document transactions from v4.0+ (replica sets) and v4.2+ (sharded clusters).

```js
const session = client.startSession();
session.startTransaction();

try {
  await accounts.updateOne(
    { _id: senderId },
    { $inc: { balance: -100 } },
    { session }
  );
  await accounts.updateOne(
    { _id: receiverId },
    { $inc: { balance: 100 } },
    { session }
  );
  await session.commitTransaction();
} catch (err) {
  await session.abortTransaction(); // Rollback on error
  throw err;
} finally {
  session.endSession();
}
```

---

## 8. Mongoose (ODM for Node.js)

Mongoose is an Object Document Mapper (ODM) that provides schema-based modeling for MongoDB in Node.js.

```js
const mongoose = require('mongoose');

// Define Schema
const userSchema = new mongoose.Schema({
  name: { type: String, required: true, trim: true },
  email: { type: String, required: true, unique: true, lowercase: true },
  age: { type: Number, min: 0, max: 120 },
  createdAt: { type: Date, default: Date.now },
});

// Add instance method
userSchema.methods.getFullName = function() { return this.name; };

// Add static method
userSchema.statics.findByEmail = function(email) {
  return this.findOne({ email });
};

// Middleware (pre-save hook)
userSchema.pre('save', async function(next) {
  if (this.isModified('password')) {
    this.password = await bcrypt.hash(this.password, 10);
  }
  next();
});

// Create model
const User = mongoose.model('User', userSchema);
```

### Mongoose Populate (Referencing)
```js
// In schema
const postSchema = new mongoose.Schema({
  author: { type: mongoose.Schema.Types.ObjectId, ref: 'User' }
});

// Fetching with population (auto-join)
const post = await Post.findById(postId).populate('author', 'name email');
```

---

## 9. Common Interview Questions

**Q: What is the difference between MongoDB and a SQL database?**
A: MongoDB is a NoSQL document database that stores flexible JSON-like documents without a fixed schema. SQL databases use structured tables with predefined schemas. MongoDB is better for hierarchical data, unstructured data, and horizontal scaling. SQL is better for complex relationships, strict consistency, and complex transactions.

**Q: What is the Aggregation Pipeline?**
A: The Aggregation Pipeline processes documents through a series of stages ($match, $group, $sort, $project, $lookup). Each stage transforms the data. It is used for reporting, analytics, and complex data transformations.

**Q: What is the difference between embedding and referencing?**
A: Embedding stores related data within the same document (one query, fast reads, data duplication). Referencing stores an ObjectId pointing to another collection (requires joins via $lookup, no duplication). Choose embedding for frequently co-accessed data and referencing for large or independently accessed data.

**Q: How do indexes work in MongoDB?**
A: An index stores a portion of a collection's data in an easy-to-traverse format (B-tree). Without an index, MongoDB scans every document (COLLSCAN). With an index, it does a fast lookup (IXSCAN). Indexes improve read performance but add overhead to write operations.

**Q: What is the ESR rule for compound indexes?**
A: ESR stands for Equality, Sort, Range. In a compound index, put fields used for exact equality matches first, then sort fields, then fields used for range queries. This ordering maximizes index utilization.

**Q: Does MongoDB support ACID transactions?**
A: Yes, since v4.0 for replica sets and v4.2 for sharded clusters. You can use `session.startTransaction()` to group multiple operations into an atomic, consistent, isolated, and durable transaction. For single-document operations, MongoDB is always ACID-compliant.
